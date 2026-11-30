#!/usr/bin/env python3
"""Audit room-render dimensions, provenance, geometry review and listing claims."""
from __future__ import annotations
import argparse, hashlib, json, re, struct, zlib
from pathlib import Path

CHECKS = ["shell", "camera", "openings", "scale", "lighting", "staging"]

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def dimensions(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if b.startswith(b"\x89PNG\r\n\x1a\n"):
        size = None
        offset = 8
        while offset + 12 <= len(b):
            n = struct.unpack(">I", b[offset:offset + 4])[0]
            typ = b[offset + 4:offset + 8]
            payload = b[offset + 8:offset + 8 + n]
            if typ == b"IHDR":
                size = struct.unpack(">II", payload[:8])
            if typ == b"IEND":
                break
            offset += 12 + n
        if size:
            return size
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

def save(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--review-job")
    p.add_argument("--verdict", choices=["pass", "fail"])
    p.add_argument("--checks", nargs="+", choices=CHECKS)
    p.add_argument("--notes")
    p.add_argument("--copy", type=Path)
    p.add_argument("--allow-unreviewed", action="store_true")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    if a.review_job:
        matches = [j for j in plan["jobs"] if j["id"] == a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error("Review requires job, verdict, notes and all six geometry checks.")
        job = matches[0]
        image = a.plan.parent / job["output"]
        dimensions(image)
        job["visual_review"] = {"verdict": a.verdict, "checks": a.checks, "notes": a.notes,
                                "image_sha256": digest(image),
                                "review_type": "agent-or-human-photo-comparison"}
        save(a.plan, plan)
    errors, pending, images = [], [], []
    reference = plan["reference_images"][0]
    ref_path = Path(reference["path"])
    try:
        if digest(ref_path) != reference["sha256"]:
            errors.append("Room reference changed after planning")
    except OSError:
        errors.append("Room reference is missing")
    seen = set()
    expected = {"4:3": 4 / 3, "16:9": 16 / 9, "3:4": 3 / 4}[plan["ratio"]]
    for job in plan["jobs"]:
        image = a.plan.parent / job["output"]
        row = {"job": job["id"], "style": job["style"], "state": job["state"]}
        try:
            if job["state"] != "succeeded":
                raise ValueError("Render not completed")
            w, h = dimensions(image)
            row["size"] = [w, h]
            if min(w, h) < 768 or abs(w / h - expected) > 0.015:
                raise ValueError(f"Require {plan['ratio']} with short edge >=768")
            sha = digest(image)
            if sha in seen:
                raise ValueError("Duplicate output reused for another style")
            seen.add(sha)
            if sha != job.get("sha256"):
                raise ValueError("File changed after generation/import")
            if not (job.get("task_id") or job.get("external_receipt")):
                raise ValueError("Missing generation receipt")
            review = job.get("visual_review") or {}
            if review.get("verdict") == "fail":
                raise ValueError("Geometry review failed")
            if not (review.get("verdict") == "pass" and review.get("image_sha256") == sha
                    and set(review.get("checks", [])) == set(CHECKS)):
                pending.append(job["id"])
        except (ValueError, OSError, struct.error) as exc:
            errors.append(f"{job['id']}: {exc}")
        images.append(row)
    if plan.get("geometry_lock_tokens", 0) < 2:
        pending.append("geometry-lock-description")
    if a.copy:
        text = a.copy.read_text(encoding="utf-8")
        banned = ["100%还原", "百分百还原", "绝对不改变户型", "全网最低", "永久免费", "包过"]
        errors.extend("Unsupported claim: " + term for term in banned if term in text)
        if re.search(r"(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}", text):
            errors.append("Credential-like string found in copy")
    report = {"technical_pass": not errors, "ready_to_publish": not errors and not pending,
              "visual_review_pending": sorted(set(pending)), "errors": errors, "images": images,
              "limits": "Automated checks prove dimensions, uniqueness and provenance. Wall/window/camera fidelity requires actual comparison with the source photo."}
    save(a.plan.parent / "audit-report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
