#!/usr/bin/env python3
"""SceneSpine product-ad keyframe gateway with price-gated submit, resume and video handoff."""
from __future__ import annotations
import argparse, hashlib, json, mimetypes, os, time, urllib.error, urllib.parse, urllib.request, uuid
from pathlib import Path

BASE = (os.environ.get("SCENESPINE_API_BASE") or "https://scenespine.cn/api/open/v1").rstrip("/")
UA = "yingmai-product-video-ads/1.0"
LOCKED_MODEL = "prod_50ad2d0cb757"
VIDEO_MODEL = "prod_11a498bf2561"
IMAGE_CAP = 4.0

def key() -> str:
    value = (os.environ.get("SCENESPINE_API_KEY") or "").strip()
    f = Path.home() / ".config/scenespine/api_key"
    if not value and f.is_file():
        value = f.read_text().strip().splitlines()[0]
    if not value:
        raise ValueError("API_KEY_NOT_CONFIGURED: see references/setup-troubleshooting-guide.md")
    return value

def request(method: str, path: str, body=None, idem: str | None = None) -> dict:
    headers = {"Authorization": "Bearer " + key(), "Accept": "application/json", "User-Agent": UA}
    data = None
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode()
        headers["Content-Type"] = "application/json"
    if idem:
        headers["Idempotency-Key"] = idem
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=70) as response:
                result = json.load(response)
            break
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:300]
            if exc.code == 429 and method == "GET" and attempt < 5:
                time.sleep(15)
                continue
            raise ValueError(f"HTTP_{exc.code}: {detail}") from exc
    else:
        raise ValueError("Rate limit did not clear after retries")
    if result.get("ok") is False:
        raise ValueError("SceneSpine rejected the request; inspect the dashboard without resubmitting.")
    return result

def upload(path: Path) -> str:
    boundary = "----ProductAd" + uuid.uuid4().hex
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
        f"Content-Type: {mime}\r\n\r\n"
    ).encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        BASE + "/files", data=body, method="POST",
        headers={"Authorization": "Bearer " + key(), "User-Agent": UA,
                 "Content-Type": "multipart/form-data; boundary=" + boundary},
    )
    with urllib.request.urlopen(req, timeout=90) as response:
        data = json.load(response)
    return data["data"]["file_id"]

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)

def credits_of(payload: dict) -> float:
    data = payload.get("data", payload)
    for name in ("credits", "total_credits", "estimated_credits", "price"):
        if isinstance(data.get(name), (int, float)):
            return float(data[name])
    for value in data.values():
        if isinstance(value, dict):
            found = credits_of(value)
            if found:
                return found
    return 0.0

def dimensions(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if b.startswith(b"\x89PNG\r\n\x1a\n"):
        import struct
        if len(b) < 24:
            raise ValueError("Truncated PNG")
        return struct.unpack(">II", b[16:24])
    if b.startswith(b"\xff\xd8"):
        import struct
        i = 2
        while i + 9 < len(b):
            if b[i] != 255:
                i += 1
                continue
            marker = b[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            if marker in (0xD8, 0xD9):
                i += 2
                continue
            i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    raise ValueError("Unsupported/corrupt raster")

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["models", "balance", "estimate", "generate", "export", "import", "video-estimate", "video-handoff"])
    p.add_argument("--plan", type=Path)
    p.add_argument("--model", default=LOCKED_MODEL)
    p.add_argument("--resolution", choices=["1K", "2K", "4K"], default="1K")
    p.add_argument("--quality", choices=["low", "medium", "high"], default="low")
    p.add_argument("--job")
    p.add_argument("--wait", type=int, default=220)
    p.add_argument("--provider", choices=["scenespine", "dashscope", "jimeng", "gemini", "openai", "native"], default="scenespine")
    p.add_argument("--image", type=Path)
    p.add_argument("--receipt")
    p.add_argument("--video-model", default=VIDEO_MODEL)
    p.add_argument("--duration", type=int, default=15)
    p.add_argument("--shot", choices=["hook", "proof", "cta"], default="hook")
    a = p.parse_args()
    if a.command in ("models", "balance"):
        path = "/models?kind=image" if a.command == "models" else "/account/balance"
        print(json.dumps(request("GET", path)["data"], ensure_ascii=False, indent=2))
        return
    if not a.plan:
        p.error("--plan is required")
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    if len(plan.get("jobs", [])) > 3:
        raise ValueError("Paid-image cap exceeded: this production build allows at most 3 generated keyframes per skill.")
    for ref in plan["reference_images"]:
        if digest(Path(ref["path"])) != ref["sha256"]:
            raise ValueError("Reference image changed after planning; make a new plan.")
    if a.command in ("video-estimate", "video-handoff"):
        body = {"kind": "video", "model_id": a.video_model, "resolution": "1080p",
                "duration_seconds": a.duration, "ratio": plan["ratio"], "n": 1}
        estimate = request("POST", "/pricing/estimate", body)
        credits = credits_of(estimate)
        if a.command == "video-estimate":
            print(json.dumps({"video_model": a.video_model, "duration_seconds": a.duration,
                              "estimate": estimate.get("data", estimate), "credits": credits,
                              "note": "Pricing only. No video job was submitted."}, ensure_ascii=False, indent=2))
            return
        shot = next((s for s in plan["shots"] if s["id"] == a.shot), None)
        if not shot:
            raise ValueError("Unknown shot")
        keyframe = next((j for j in plan["jobs"] if j["shot"] == a.shot), None)
        payload = {
            "endpoint": BASE + "/videos/generations",
            "method": "POST",
            "headers": {"Authorization": "Bearer <SCENESPINE_API_KEY>",
                        "Content-Type": "application/json",
                        "Idempotency-Key": "<stable-unique-key-generated-by-executing-agent>"},
            "body": {**body, "prompt": shot["video_prompt"],
                     "reference_file_ids": ["<upload the matching keyframe with POST /files first>"]},
            "local_keyframe": str((a.plan.parent / keyframe["output"]).resolve()) if keyframe else None,
            "estimated_credits": credits,
            "estimated_cost_note": "Video is billed per second and is separate from the 3-image cap.",
            "submission_status": "NOT_SUBMITTED",
            "required_next_step": "A human must explicitly authorize cost, upload the keyframe, generate an Idempotency-Key, then execute this payload and persist the returned task_id.",
            "polling": {"endpoint": BASE + "/tasks/{task_id}", "terminal_states": ["succeeded", "failed", "cancelled"]},
        }
        target = a.plan.parent / "video-job-payload.json"
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"handoff": str(target), "estimated_credits": credits,
                          "submission_status": "NOT_SUBMITTED"}, ensure_ascii=False))
        return
    jobs = [j for j in plan["jobs"] if not a.job or j["id"] == a.job]
    if not jobs:
        p.error("Unknown job id")
    if a.command == "export":
        handoff = {"provider": a.provider, "discipline": plan["discipline"],
                   "instructions": "Supply every product reference in order in image-to-image/edit mode. Preserve product silhouette, lid/carry-loop geometry, material finish and visible colours. Do not add text, logos or accessories. Import real outputs with receipts.",
                   "references": plan["reference_images"], "jobs": jobs}
        (a.plan.parent / "provider-handoff.json").write_text(json.dumps(handoff, ensure_ascii=False, indent=2) + "\n")
        print("Wrote provider-handoff.json; no paid call was made.")
        return
    if a.command == "import":
        if len(jobs) != 1 or not a.image or not a.receipt:
            p.error("import requires --job, --image and --receipt")
        job = jobs[0]
        if job["state"] not in ("planned", "external"):
            raise ValueError("Refusing to overwrite an existing SceneSpine job; create a fresh plan.")
        target = a.plan.parent / job["output"]
        if a.image.resolve() != target.resolve():
            target.write_bytes(a.image.read_bytes())
        dimensions(target)
        job.update(state="succeeded", provider=a.provider, external_receipt=a.receipt,
                   sha256=digest(target), visual_review=None)
        save(a.plan, plan)
        print("Imported an actual image; visual product review is still required.")
        return
    if a.provider != "scenespine":
        p.error("Use export -> alternate provider -> import; this CLI directly operates SceneSpine only.")
    if a.model != LOCKED_MODEL:
        raise ValueError("This production build locks prod_50ad2d0cb757 for cost and consistency.")
    if a.command == "estimate":
        total = 0.0
        for job in jobs:
            body = {"kind": "image", "model_id": a.model, "resolution": a.resolution,
                    "quality": a.quality, "ratio": plan["ratio"], "n": 1}
            result = request("POST", "/pricing/estimate", body)
            credits = credits_of(result)
            if credits and credits >= IMAGE_CAP:
                raise ValueError(f"Estimate {credits} >= 4 credits; reduce tier.")
            total += credits
            print(json.dumps({"job": job["id"], "estimate": result.get("data", result), "credits": credits}, ensure_ascii=False))
        print(json.dumps({"images": len(jobs), "total_estimated_credits": total}, ensure_ascii=False))
        return

    # Submit every planned job first, then poll as a batch.
    for job in jobs:
        if job["state"] == "succeeded":
            if not (a.plan.parent / job["output"]).is_file():
                raise ValueError("A succeeded output is missing; restore it instead of paying again.")
            continue
        if job["state"] in ("failed", "cancelled"):
            raise ValueError(f"{job['id']} is terminal; create a new plan for an intentional retry.")
        if job["state"] not in ("planned", "submitting", "pending"):
            raise ValueError(f"Unknown job state: {job['state']}")
        if not job.get("task_id"):
            body = {"kind": "image", "model_id": a.model, "resolution": a.resolution,
                    "quality": a.quality, "ratio": plan["ratio"], "n": 1}
            estimate = request("POST", "/pricing/estimate", body)
            credits = credits_of(estimate)
            if not credits or credits >= IMAGE_CAP:
                raise ValueError(f"Refusing unpriced/expensive image: {credits} credits")
            for ref in plan["reference_images"]:
                if not ref.get("file_id"):
                    ref["file_id"] = upload(Path(ref["path"]))
                    save(a.plan, plan)
            spec = {"model_id": a.model, "resolution": a.resolution, "quality": a.quality, "ratio": plan["ratio"]}
            fingerprint = hashlib.sha256(json.dumps(
                {"prompt": job["prompt"], "spec": spec,
                 "refs": [{k: v for k, v in r.items() if k != "file_id"} for r in plan["reference_images"]]},
                sort_keys=True).encode()).hexdigest()
            job.setdefault("idempotency_key", "productvideo-" + uuid.uuid4().hex)
            job.update(fingerprint=fingerprint, spec=spec, estimated_credits=credits, state="submitting")
            save(a.plan, plan)
            body.update(prompt=job["prompt"])
            if plan["reference_images"]:
                body["reference_file_ids"] = [r["file_id"] for r in plan["reference_images"]]
            result = request("POST", "/images/generations", body, job["idempotency_key"])
            job.update(task_id=result["data"]["task_id"], provider="scenespine", state="pending")
            save(a.plan, plan)
            with (a.plan.parent / "generation-log.jsonl").open("a", encoding="utf-8") as log:
                log.write(json.dumps({"job": job["id"], "model": a.model, "resolution": a.resolution,
                                      "quality": a.quality, "credits": credits,
                                      "task_id": job["task_id"]}, ensure_ascii=False) + "\n")
        print(json.dumps({"job": job["id"], "task_id": job.get("task_id"), "state": job["state"]}))

    deadline = time.monotonic() + max(0, min(a.wait, 900))
    active = [j for j in jobs if j["state"] in ("pending", "submitting")]
    while active and time.monotonic() < deadline:
        for job in list(active):
            data = request("GET", "/tasks/" + urllib.parse.quote(job["task_id"]))["data"]
            state = data.get("status", "pending")
            if state == "succeeded":
                result = data.get("result") or {}
                urls = result.get("refs") or ([result["ref"]] if result.get("ref") else [])
                if not urls or not str(urls[0]).startswith("https"):
                    raise ValueError("Task returned no secure image URL")
                target = a.plan.parent / job["output"]
                part = target.with_suffix(".part")
                with urllib.request.urlopen(urls[0], timeout=90) as response:
                    part.write_bytes(response.read())
                dimensions(part)
                part.replace(target)
                job.update(state="succeeded", sha256=digest(target))
                active.remove(job)
                with (a.plan.parent / "generation-log.jsonl").open("a", encoding="utf-8") as log:
                    log.write(json.dumps({"job": job["id"], "task_id": job["task_id"],
                                          "sha256": job["sha256"]}, ensure_ascii=False) + "\n")
            elif state in ("failed", "cancelled"):
                job["state"] = state
                active.remove(job)
                raise ValueError(f"Task {job['task_id']} {state}; no automatic paid retry.")
            save(a.plan, plan)
        if active:
            time.sleep(8)
    print(json.dumps({"states": {j["id"]: j["state"] for j in jobs}}, ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        raise SystemExit(str(exc))
