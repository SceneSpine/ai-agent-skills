#!/usr/bin/env python3
"""SceneSpine gateway for cost-guarded keyframes, resume, and video handoff."""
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
        "User-Agent": "yingmai-short-video-director/1.0",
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
    boundary = "----ShortVideo" + uuid.uuid4().hex
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"reference{path.suffix}\"\r\n"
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


def price(ratio: str) -> float:
    result = request("POST", "/pricing/estimate", {
        "kind": "image",
        "model_id": MODEL,
        "resolution": RESOLUTION,
        "quality": QUALITY,
        "ratio": ratio,
        "n": 1,
    })
    return float(result["data"].get("estimated_credits") or IMAGE_CREDITS)


def guard() -> None:
    if (MODEL, RESOLUTION, QUALITY) != ("prod_50ad2d0cb757", "1K", "low"):
        raise ValueError("Only prod_50ad2d0cb757 at 1K/low is permitted for this production run.")
    if IMAGE_CREDITS >= 4:
        raise ValueError("Image budget violates the <4 credits hard limit.")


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
            if offset + 12 + length > len(data):
                raise ValueError("Truncated PNG")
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


def record(directory: Path, row: dict) -> None:
    entry = dict(row)
    entry["logged_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with (directory / "provenance.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


def download(url: str, target: Path) -> None:
    part = target.with_suffix(target.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "yingmai-short-video-director/1.0"})
    with urllib.request.urlopen(req, timeout=90) as response:
        part.write_bytes(response.read())
    dimensions(part)
    part.replace(target)


def submit(prompt: str, ratio: str, refs: list[str], output: Path, directory: Path) -> dict:
    guard()
    credits = price(ratio)
    if credits >= 4:
        raise ValueError(f"Provider estimate {credits} credits exceeds the <4 limit.")
    file_ids = []
    for ref in refs:
        file_ids.append(ref if ref.startswith("file_") else upload(Path(ref)))
    task_id = None
    deadline = time.monotonic() + 180
    body = {
        "prompt": prompt,
        "model_id": MODEL,
        "resolution": RESOLUTION,
        "quality": QUALITY,
        "ratio": ratio,
        "n": 1,
    }
    if file_ids:
        body["reference_file_ids"] = file_ids
    created = request("POST", "/images/generations", body, "sv-" + uuid.uuid4().hex)
    task_id = created["data"]["task_id"]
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
                "provider": "scenespine",
                "model": MODEL,
                "resolution": RESOLUTION,
                "quality": QUALITY,
                "ratio": ratio,
                "credits": IMAGE_CREDITS,
                "task_id": task_id,
                "output": output.name,
                "sha256": digest(output),
                "bytes": output.stat().st_size,
                "size": list(dimensions(output)),
            }
            record(directory, row)
            return row
        if status in ("failed", "cancelled"):
            raise ValueError(f"Task {task_id} {status}; no automatic paid retry.")
        time.sleep(3)
    raise ValueError(f"Task {task_id} is still pending; rerun with the same plan to resume.")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["models", "balance", "still", "estimate", "generate", "export", "import", "video"])
    p.add_argument("--plan", type=Path)
    p.add_argument("--prompt")
    p.add_argument("--out", type=Path)
    p.add_argument("--ratio", default="9:16")
    p.add_argument("--job")
    p.add_argument("--provider", choices=["scenespine", "dashscope", "jimeng", "gemini", "openai", "native"], default="scenespine")
    p.add_argument("--image", type=Path)
    p.add_argument("--receipt")
    p.add_argument("--model", help="Video model ID for the video handoff command")
    p.add_argument("--duration", type=int, default=5)
    args = p.parse_args()
    if args.command in ("models", "balance"):
        path = "/models?kind=image" if args.command == "models" else "/account/balance"
        data = request("GET", path)["data"]
        if args.command == "balance":
            data = {k: data.get(k) for k in ("available_credits", "open_api_held_credits")}
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    if args.command == "still":
        if not args.prompt or not args.out:
            p.error("still requires --prompt and --out")
        args.out = args.out.expanduser().resolve()
        if args.out.exists():
            p.error("Output exists; choose a new filename to preserve provenance.")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        row = submit(args.prompt, args.ratio, [], args.out, args.out.parent)
        print(json.dumps(row, ensure_ascii=False, indent=2))
        return
    if not args.plan:
        p.error("--plan required")
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    for ref in plan.get("reference_images", []):
        path = Path(ref["path"])
        if not path.is_file() or digest(path) != ref["sha256"]:
            raise ValueError("Reference changed since planning; create a new plan.")
    jobs = [j for j in plan["jobs"] if not args.job or j["id"] == args.job]
    if not jobs:
        p.error("Unknown job ID")
    if args.command == "estimate":
        credits = price(plan["ratio"])
        print(json.dumps({
            "model": MODEL,
            "resolution": RESOLUTION,
            "quality": QUALITY,
            "ratio": plan["ratio"],
            "jobs": len(jobs),
            "estimated_credits_each": max(credits, IMAGE_CREDITS),
            "estimated_credits_total": max(credits, IMAGE_CREDITS) * len(jobs),
        }, ensure_ascii=False, indent=2))
        return
    if args.command == "export":
        payload = {
            "provider": args.provider,
            "instructions": (
                "Send every reference image in order with its role and the matching prompt. "
                "Use reference-image/edit mode, never silent text-only generation. "
                "Import each real result with the external tool receipt."
            ),
            "references": plan.get("reference_images", []),
            "jobs": jobs,
        }
        target = args.plan.parent / "provider-handoff.json"
        save(target, payload)
        print(json.dumps({"handoff": str(target.resolve()), "provider": args.provider}, ensure_ascii=False))
        return
    if args.command == "import":
        if len(jobs) != 1 or not args.image or not args.receipt:
            p.error("import requires --job, --image and --receipt")
        job = jobs[0]
        if job["state"] not in ("planned", "external"):
            raise ValueError("Refusing to overwrite an existing paid task or output.")
        args.image = args.image.expanduser().resolve()
        dimensions(args.image)
        target = args.plan.parent / job["output"]
        if args.image != target.resolve():
            shutil.copyfile(args.image, target)
        job.update(state="succeeded", provider=args.provider, external_receipt=args.receipt,
                   sha256=digest(target), credits=0, visual_review=None)
        save(args.plan, plan)
        record(args.plan.parent, {
            "provider": args.provider,
            "model": "external",
            "credits": 0,
            "task_id": args.receipt,
            "output": target.name,
            "sha256": digest(target),
            "size": list(dimensions(target)),
        })
        print("Imported real output; visual review is still required.")
        return
    if args.command == "video":
        if not args.model or not jobs:
            p.error("video requires --model and a succeeded keyframe")
        job = jobs[0]
        if job["state"] != "succeeded":
            raise ValueError("Generate/import the keyframe before creating a video task.")
        ref_id = upload(args.plan.parent / job["output"])
        prompt = f"Animate this approved keyframe as a {args.duration}-second shot: {job['label']}. " \
                 "Preserve identity, product geometry and lighting; one continuous camera move; no text or logos."
        result = request("POST", "/videos/generations", {
            "prompt": prompt,
            "model_id": args.model,
            "resolution": "720p",
            "ratio": plan["ratio"],
            "duration_seconds": args.duration,
            "reference_file_ids": [ref_id],
        }, "sv-video-" + uuid.uuid4().hex)
        job["video_task_id"] = result["data"]["task_id"]
        save(args.plan, plan)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    for job in jobs:
        if job["state"] == "succeeded":
            if not (args.plan.parent / job["output"]).is_file():
                raise ValueError("Succeeded output is missing; restore it rather than paying twice.")
            continue
        refs = [ref["path"] for ref in plan.get("reference_images", [])]
        row = submit(job["prompt"], plan["ratio"], refs, args.plan.parent / job["output"], args.plan.parent)
        job.update(state="succeeded", task_id=row["task_id"], sha256=row["sha256"], credits=row["credits"])
        save(args.plan, plan)
        print(json.dumps({"job": job["id"], "task_id": row["task_id"], "state": "succeeded"}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"HTTP_{exc.code}: request stopped; task history preserved. No automatic paid retry.")
    except (ValueError, KeyError, OSError) as exc:
        raise SystemExit(str(exc))
