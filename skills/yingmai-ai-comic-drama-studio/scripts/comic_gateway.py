#!/usr/bin/env python3
"""SceneSpine gateway for character sheets, reference-locked panels and video handoff."""
from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path

BASE = (os.environ.get("SCENESPINE_API_BASE") or "https://scenespine.cn/api/open/v1").rstrip("/")
MODEL = "prod_50ad2d0cb757"
RESOLUTION = "1K"
QUALITY = "low"
IMAGE_CREDITS = 3.0


def api_key() -> str:
    value = os.environ.get("SCENESPINE_API_KEY", "").strip()
    path = Path.home() / ".config/scenespine/api_key"
    if not value and path.is_file():
        lines = path.read_text(encoding="utf-8").strip().splitlines()
        value = lines[0].strip() if lines else ""
    if not value:
        raise ValueError("API_KEY_NOT_CONFIGURED: see references/setup-troubleshooting-guide.md")
    return value


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def request(method: str, path: str, body=None, idem=None) -> dict:
    headers = {
        "Authorization": "Bearer " + api_key(),
        "Accept": "application/json",
        "User-Agent": "yingmai-ai-comic-drama/1.0",
    }
    if idem:
        headers["Idempotency-Key"] = idem
    if isinstance(body, dict):
        body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=60) as response:
        result = json.load(response)
    if result.get("ok") is False:
        raise ValueError("SceneSpine request failed; inspect the provider dashboard.")
    return result


def upload(path: Path) -> str:
    boundary = "----Comic" + uuid.uuid4().hex
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"character{path.suffix}\"\r\n"
        f"Content-Type: {mime}\r\n\r\n".encode()
        + path.read_bytes()
        + f"\r\n--{boundary}--\r\n".encode()
    )
    req = urllib.request.Request(
        BASE + "/files",
        data=body,
        method="POST",
        headers={
            "Authorization": "Bearer " + api_key(),
            "Content-Type": "multipart/form-data; boundary=" + boundary,
        },
    )
    with urllib.request.urlopen(req, timeout=60) as response:
        data = json.load(response)
    return data["data"]["file_id"]


def dimensions(path: Path) -> tuple[int, int]:
    import struct
    import zlib

    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        offset = 8
        size = None
        compressed = []
        ended = False
        while offset + 12 <= len(data):
            length = struct.unpack(">I", data[offset:offset + 4])[0]
            kind = data[offset + 4:offset + 8]
            payload = data[offset + 8:offset + 8 + length]
            if kind == b"IHDR":
                size = struct.unpack(">II", payload[:8])
            if kind == b"IDAT":
                compressed.append(payload)
            if kind == b"IEND":
                ended = True
                break
            offset += 12 + length
        if not size or not ended or not compressed:
            raise ValueError("Incomplete PNG")
        dec = zlib.decompressobj()
        dec.decompress(b"".join(compressed), max_length=size[0] * size[1] * 16 + size[1] + 1024)
        return int(size[0]), int(size[1])
    if data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9"):
        i = 2
        while i < len(data):
            if data[i] != 255:
                i += 1
                continue
            while i < len(data) and data[i] == 255:
                i += 1
            marker = data[i]
            i += 1
            if marker in (0xd8, 0xd9, 0x01) or 0xd0 <= marker <= 0xd7:
                continue
            length = int.from_bytes(data[i:i + 2], "big")
            if marker in (0xc0, 0xc1, 0xc2):
                height, width = struct.unpack(">HH", data[i + 3:i + 7])
                return int(width), int(height)
            if length < 2:
                break
            i += length
    raise ValueError("Use a real PNG/JPEG image")


def price(ratio: str) -> float:
    result = request("POST", "/pricing/estimate", {
        "kind": "image", "model_id": MODEL, "resolution": RESOLUTION,
        "quality": QUALITY, "ratio": ratio, "n": 1,
    })
    return max(float(result["data"].get("estimated_credits") or IMAGE_CREDITS), IMAGE_CREDITS)


def record(directory: Path, row: dict) -> None:
    row = dict(row)
    row["logged_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with (directory / "provenance.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def download(url: str, target: Path) -> None:
    part = target.with_suffix(target.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "yingmai-ai-comic-drama/1.0"})
    with urllib.request.urlopen(req, timeout=90) as response:
        part.write_bytes(response.read())
    dimensions(part)
    part.replace(target)


def submit(prompt: str, ratio: str, refs: list[str], output: Path, directory: Path) -> dict:
    if (MODEL, RESOLUTION, QUALITY) != ("prod_50ad2d0cb757", "1K", "low") or IMAGE_CREDITS >= 4:
        raise ValueError("Cost guard: only prod_50ad2d0cb757 at 1K/low is permitted.")
    credits = price(ratio)
    if credits >= 4:
        raise ValueError("Cost guard: provider estimate is not below 4 credits.")
    file_ids = [ref if ref.startswith("file_") else upload(Path(ref)) for ref in refs]
    body = {
        "prompt": prompt, "model_id": MODEL, "resolution": RESOLUTION,
        "quality": QUALITY, "ratio": ratio, "n": 1,
    }
    if file_ids:
        body["reference_file_ids"] = file_ids
    created = request("POST", "/images/generations", body, "comic-" + uuid.uuid4().hex)
    task_id = created["data"]["task_id"]
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        data = request("GET", "/tasks/" + urllib.parse.quote(task_id))["data"]
        status = data.get("status", "pending")
        if status == "succeeded":
            result = data.get("result") or {}
            urls = result.get("refs") or ([result["ref"]] if result.get("ref") else [])
            if not urls or urllib.parse.urlparse(urls[0]).scheme != "https":
                raise ValueError("Task returned no secure image URL")
            download(urls[0], output)
            row = {
                "provider": "scenespine", "model": MODEL, "resolution": RESOLUTION,
                "quality": QUALITY, "ratio": ratio, "credits": IMAGE_CREDITS,
                "task_id": task_id, "output": output.name, "sha256": digest(output),
                "bytes": output.stat().st_size, "size": list(dimensions(output)),
            }
            record(directory, row)
            return row
        if status in ("failed", "cancelled"):
            raise ValueError(f"Task {task_id} {status}; no automatic paid retry.")
        time.sleep(3)
    raise ValueError(f"Task {task_id} still pending; rerun the same command to resume.")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["models", "balance", "still", "estimate", "generate", "export", "import", "video"])
    p.add_argument("--plan", type=Path)
    p.add_argument("--prompt")
    p.add_argument("--out", type=Path)
    p.add_argument("--ratio", default="3:4")
    p.add_argument("--job")
    p.add_argument("--provider", choices=["scenespine", "dashscope", "jimeng", "gemini", "openai", "native"], default="scenespine")
    p.add_argument("--image", type=Path)
    p.add_argument("--receipt")
    p.add_argument("--model")
    p.add_argument("--duration", type=int, default=5)
    a = p.parse_args()
    if a.command in ("models", "balance"):
        path = "/models?kind=image" if a.command == "models" else "/account/balance"
        data = request("GET", path)["data"]
        if a.command == "balance":
            data = {k: data.get(k) for k in ("available_credits", "open_api_held_credits")}
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    if a.command == "still":
        if not a.prompt or not a.out:
            p.error("still requires --prompt and --out")
        target = a.out.expanduser().resolve()
        if target.exists():
            p.error("Output exists; choose a new filename.")
        target.parent.mkdir(parents=True, exist_ok=True)
        print(json.dumps(submit(a.prompt, a.ratio, [], target, target.parent), ensure_ascii=False, indent=2))
        return
    if not a.plan:
        p.error("--plan required")
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    for ref in plan.get("reference_images", []):
        if not Path(ref["path"]).is_file() or digest(Path(ref["path"])) != ref["sha256"]:
            raise ValueError("Character reference changed; create a new plan.")
    jobs = [j for j in plan["jobs"] if not a.job or j["id"] == a.job]
    if not jobs:
        p.error("Unknown job ID")
    if a.command == "estimate":
        each = price(plan["ratio"])
        if each >= 4:
            raise ValueError("Price estimate is not below the 4-credit limit.")
        print(json.dumps({
            "model": MODEL, "resolution": RESOLUTION, "quality": QUALITY,
            "panels": len(jobs), "credits_each": each, "credits_total": each * len(jobs),
        }, ensure_ascii=False, indent=2))
        return
    if a.command == "export":
        target = a.plan.parent / "provider-handoff.json"
        save(target, {
            "provider": a.provider,
            "instructions": "Supply the character sheet plus each panel prompt. Keep the same cast, outfit and hairstyle; import each real result with its receipt.",
            "references": plan.get("reference_images", []),
            "jobs": jobs,
        })
        print(json.dumps({"handoff": str(target.resolve()), "provider": a.provider}, ensure_ascii=False))
        return
    if a.command == "import":
        if len(jobs) != 1 or not a.image or not a.receipt:
            p.error("import requires --job, --image and --receipt")
        job = jobs[0]
        if job["state"] not in ("planned", "external"):
            raise ValueError("Refusing to overwrite an existing task or output.")
        source = a.image.expanduser().resolve()
        dimensions(source)
        target = a.plan.parent / job["output"]
        if source != target.resolve():
            shutil.copyfile(source, target)
        job.update(state="succeeded", external_receipt=a.receipt, provider=a.provider,
                   sha256=digest(target), credits=0, visual_review=None)
        save(a.plan, plan)
        print("Imported real panel; visual review is still required.")
        return
    if a.command == "video":
        if not a.model:
            p.error("video requires a live --model")
        job = jobs[0]
        if job["state"] != "succeeded":
            raise ValueError("Generate the panel before submitting a video.")
        ref_id = upload(a.plan.parent / job["output"])
        result = request("POST", "/videos/generations", {
            "prompt": f"Animate this approved comic-drama panel as a {a.duration}-second cinematic shot. "
                      "Preserve character identity, costume and framing; one camera move; no text or logos.",
            "model_id": a.model, "resolution": "720p", "ratio": plan["ratio"],
            "duration_seconds": a.duration, "reference_file_ids": [ref_id],
        }, "comic-video-" + uuid.uuid4().hex)
        job["video_task_id"] = result["data"]["task_id"]
        save(a.plan, plan)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    for job in jobs:
        if job["state"] == "succeeded":
            if not (a.plan.parent / job["output"]).is_file():
                raise ValueError("Succeeded panel missing; restore it instead of paying twice.")
            continue
        refs = [ref["path"] for ref in plan.get("reference_images", [])]
        row = submit(job["prompt"], plan["ratio"], refs, a.plan.parent / job["output"], a.plan.parent)
        job.update(state="succeeded", task_id=row["task_id"], sha256=row["sha256"], credits=row["credits"])
        save(a.plan, plan)
        print(json.dumps({"job": job["id"], "task_id": row["task_id"], "state": "succeeded"}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"HTTP_{exc.code}: request stopped; task history preserved. No automatic paid retry.")
    except (ValueError, KeyError, OSError) as exc:
        raise SystemExit(str(exc))
