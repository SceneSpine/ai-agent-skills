#!/usr/bin/env python3
"""Audit 15-second ad timeline, keyframes, caption pacing and truthful video status."""
from __future__ import annotations
import argparse, hashlib, json, re, struct
from pathlib import Path

CHECKS = ["product", "timeline", "composition", "brand_safety", "consistency"]

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def dimensions(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if b.startswith(b"\x89PNG"):
        return struct.unpack(">II", b[16:24])
    if b.startswith(b"\xff\xd8"):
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
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--review-job")
    p.add_argument("--verdict", choices=["pass", "fail"])
    p.add_argument("--checks", nargs="+", choices=CHECKS)
    p.add_argument("--notes")
    p.add_argument("--allow-unreviewed", action="store_true")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    if a.review_job:
        matches = [j for j in plan["jobs"] if j["id"] == a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error("Review requires job, verdict, notes and all five ad checks.")
        job = matches[0]
        image = a.plan.parent / job["output"]
        dimensions(image)
        job["visual_review"] = {"verdict": a.verdict, "checks": a.checks, "notes": a.notes,
                                "image_sha256": digest(image), "review_type": "agent-or-human-storyboard-review"}
        a.plan.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    errors, pending, images = [], [], []
    if plan.get("video_policy", {}).get("status") != "NOT_GENERATED":
        errors.append("This build must not claim a generated video")
    mp4s = list(a.plan.parent.rglob("*.mp4")) + list(a.plan.parent.rglob("*.mov"))
    if mp4s:
        errors.append("Unexpected video file present: " + ", ".join(x.name for x in mp4s))
    shots = plan["shots"]
    if len(shots) != 3:
        errors.append("Exactly three shots are required")
    if shots and (shots[0]["start"] != 0 or shots[-1]["end"] != plan["duration_seconds"]):
        errors.append("Timeline must start at 0 and end at 15 seconds")
    for left, right in zip(shots, shots[1:]):
        if left["end"] != right["start"]:
            errors.append(f"Timeline gap/overlap between {left['id']} and {right['id']}")
    total = sum(max(0, s["end"] - s["start"]) for s in shots)
    if total != plan["duration_seconds"]:
        errors.append(f"Timeline duration {total}s does not equal 15s")
    for shot in shots:
        duration = shot["end"] - shot["start"]
        chars = len(re.sub(r"\s+", "", shot["caption"]))
        if chars / max(duration, 0.1) > 12:
            errors.append(f"{shot['id']} caption is too dense for reading ({chars} chars / {duration}s)")
    all_copy = " ".join([s["caption"] + " " + s["voiceover"] for s in shots] + [plan["offer"]])
    banned = ["最好", "第一", "全网", "绝对", "100%", "永久", "保证", "治愈", "秒杀", "顶级", "唯一", "guaranteed", "cure"]
    for term in banned:
        if term.lower() in all_copy.lower():
            errors.append("Unsupported claim: " + term)
    seen = set()
    for job in plan["jobs"]:
        image = a.plan.parent / job["output"]
        row = {"job": job["id"], "shot": job["shot"], "state": job["state"]}
        try:
            if job["state"] != "succeeded":
                raise ValueError("Keyframe not completed")
            w, h = dimensions(image)
            row["size"] = [w, h]
            if min(w, h) < 720 or abs(w / h - 9 / 16) > 0.015:
                raise ValueError("Keyframes require 9:16 with short edge >=720")
            sha = digest(image)
            if sha in seen:
                raise ValueError("Duplicate keyframe")
            seen.add(sha)
            if sha != job.get("sha256"):
                raise ValueError("File changed after generation")
            if not (job.get("task_id") or job.get("external_receipt")):
                raise ValueError("Missing generation receipt")
            review = job.get("visual_review") or {}
            if review.get("verdict") == "fail":
                raise ValueError("Storyboard review failed")
            if not (review.get("verdict") == "pass" and review.get("image_sha256") == sha
                    and set(review.get("checks", [])) == set(CHECKS)):
                pending.append(job["id"])
        except (ValueError, OSError, struct.error) as exc:
            errors.append(f"{job['id']}: {exc}")
        images.append(row)
    report = {"technical_pass": not errors, "ready_to_publish": not errors and not pending,
              "visual_review_pending": sorted(set(pending)), "errors": errors, "images": images,
              "video_status": "STORYBOARD_ONLY_NOT_GENERATED",
              "paid_image_count": len(plan["jobs"]),
              "limits": "Timeline, caption pacing, image dimensions, provenance and absence of an MP4 are automated. Product consistency and visual ad quality require human/Agent review."}
    (a.plan.parent / "audit-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
