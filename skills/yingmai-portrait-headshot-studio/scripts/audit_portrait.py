#!/usr/bin/env python3
"""Audit headshot dimensions, identity review, consent record and sensitive claims."""
from __future__ import annotations
import argparse, hashlib, json, re, struct
from pathlib import Path

CHECKS = ["identity", "anatomy", "skin", "styling", "consent"]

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
    p.add_argument("--copy", type=Path)
    p.add_argument("--allow-unreviewed", action="store_true")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    if a.review_job:
        matches = [j for j in plan["jobs"] if j["id"] == a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error("Review requires job, verdict, notes and all five portrait checks.")
        job = matches[0]
        image = a.plan.parent / job["output"]
        dimensions(image)
        job["visual_review"] = {"verdict": a.verdict, "checks": a.checks, "notes": a.notes,
                                "image_sha256": digest(image), "review_type": "agent-or-human-identity-comparison"}
        a.plan.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    errors, pending, images = [], [], []
    if not plan.get("consent", {}).get("adult_confirmed"):
        errors.append("Missing adult/authorization consent record")
    ref = plan["reference_images"][0]
    try:
        if digest(Path(ref["path"])) != ref["sha256"]:
            errors.append("Identity reference changed after planning")
    except OSError:
        errors.append("Identity reference missing")
    seen = set()
    for job in plan["jobs"]:
        image = a.plan.parent / job["output"]
        row = {"job": job["id"], "look": job["look"], "state": job["state"]}
        try:
            if job["state"] != "succeeded":
                raise ValueError("Headshot not completed")
            w, h = dimensions(image)
            row["size"] = [w, h]
            if min(w, h) < 768 or abs(w / h - 0.75) > 0.015:
                raise ValueError("Headshots require 3:4 with short edge >=768")
            sha = digest(image)
            if sha in seen:
                raise ValueError("Duplicate headshot")
            seen.add(sha)
            if sha != job.get("sha256"):
                raise ValueError("File changed after generation")
            if not (job.get("task_id") or job.get("external_receipt")):
                raise ValueError("Missing generation receipt")
            review = job.get("visual_review") or {}
            if review.get("verdict") == "fail":
                raise ValueError("Identity review failed")
            if not (review.get("verdict") == "pass" and review.get("image_sha256") == sha
                    and set(review.get("checks", [])) == set(CHECKS)):
                pending.append(job["id"])
        except (ValueError, OSError, struct.error) as exc:
            errors.append(f"{job['id']}: {exc}")
        images.append(row)
    if a.copy:
        text = a.copy.read_text(encoding="utf-8")
        banned = ["100%像本人", "完全一模一样", "保证录用", "最帅", "最美", "逆龄十岁", "永久保存"]
        errors.extend("Unsupported claim: " + term for term in banned if term in text)
        if re.search(r"(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}", text):
            errors.append("Credential-like string found in copy")
    report = {"technical_pass": not errors, "ready_to_publish": not errors and not pending,
              "visual_review_pending": sorted(set(pending)), "errors": errors, "images": images,
              "consent": plan.get("consent"),
              "limits": "The audit verifies dimensions, provenance and consent recording. Identity, facial anatomy and skin realism require actual visual comparison; outputs are retouched representations, not identity verification."}
    (a.plan.parent / "audit-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
