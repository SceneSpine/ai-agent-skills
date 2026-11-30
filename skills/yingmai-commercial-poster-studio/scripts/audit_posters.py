#!/usr/bin/env python3
"""Audit poster copy hierarchy, ad-law risk, exact pixels and visual review."""
from __future__ import annotations

import argparse
import json
import re
import struct
import zlib
from pathlib import Path

REVIEW_CHECKS = ["hierarchy", "subject", "palette", "safearea"]
BANNED = ("全网第一", "绝对", "100%", "永久", "包治", "零风险", "国家级", "顶级", "史上最低", "最终解释权")


def digest(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def dimensions(path: Path) -> tuple[int, int]:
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
    raise ValueError("Unsupported/corrupt image")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--review-job")
    p.add_argument("--verdict", choices=["pass", "fail"])
    p.add_argument("--notes")
    p.add_argument("--checks", nargs="+", choices=REVIEW_CHECKS)
    p.add_argument("--copy", type=Path)
    p.add_argument("--posters", type=Path, help="Optional directory of rendered posters")
    p.add_argument("--allow-unreviewed", action="store_true")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    if a.review_job:
        matches = [j for j in plan["jobs"] if j["id"] == a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(REVIEW_CHECKS):
            p.error("Review requires an existing background, verdict, notes and all four checks")
        job = matches[0]
        image = a.plan.parent / job["output"]
        dimensions(image)
        job["visual_review"] = {
            "verdict": a.verdict,
            "checks": a.checks,
            "notes": a.notes,
            "image_sha256": digest(image),
            "review_type": "agent-or-human-visual-comparison",
        }
        save(a.plan, plan)

    errors, pending, rows = [], [], []
    if len(plan.get("all_styles", [])) != 6:
        errors.append("The style system must document six poster styles.")
    if len(plan.get("variants", [])) != 3 or len(plan.get("jobs", [])) != 3:
        errors.append("Default production must produce exactly three selected styles.")
    if len({v["style"] for v in plan.get("variants", [])}) != 3:
        errors.append("Three variants must use three distinct styles.")
    for field in ("event", "date", "venue", "offer", "cta", "fineprint"):
        if not str(plan.get(field, "")).strip():
            errors.append("Missing mandatory poster field: " + field)
    for variant in plan.get("variants", []):
        if not variant.get("date") or not variant.get("venue") or not variant.get("cta"):
            errors.append(f"Variant {variant['index']}: incomplete info hierarchy.")
        if len(variant.get("headline", "")) > 16:
            errors.append(f"Variant {variant['index']}: headline too long.")
        if len(variant.get("subhead", "")) > 28:
            errors.append(f"Variant {variant['index']}: offer line too long.")
        if len(variant.get("cta", "")) > 10:
            errors.append(f"Variant {variant['index']}: CTA too long.")
        if len(variant.get("fineprint", "")) > 54:
            errors.append(f"Variant {variant['index']}: fine print too long.")
        text = "".join(str(variant.get(k, "")) for k in ("headline", "subhead", "cta", "fineprint"))
        for term in BANNED:
            if term in text:
                errors.append(f"Variant {variant['index']}: risky term {term}")
    if "最终解释权" in plan.get("fineprint", ""):
        errors.append("Remove the legally risky 'final interpretation' wording.")
    paid = sum(1 for j in plan["jobs"] if j["state"] == "succeeded" and j.get("credits"))
    if paid > 3:
        errors.append("Paid image count exceeds 3.")

    seen = set()
    for job in plan["jobs"]:
        target = a.plan.parent / job["output"]
        row = {"job": job["id"], "style": job["style"], "state": job["state"]}
        try:
            if job["state"] != "succeeded":
                raise ValueError("Output not completed")
            width, height = dimensions(target)
            row["size"] = [width, height]
            if min(width, height) < 720 or abs(width / height - 0.75) > 0.03:
                raise ValueError("Background must be 3:4 with short edge >=720")
            sha = digest(target)
            if sha in seen:
                raise ValueError("Duplicate background reused across styles")
            seen.add(sha)
            if job.get("sha256") != sha:
                raise ValueError("Output changed after generation/import")
            if not (job.get("task_id") or job.get("external_receipt")):
                raise ValueError("Missing actual generation receipt")
            review = job.get("visual_review") or {}
            if review.get("verdict") == "fail":
                raise ValueError("Visual review rejected this background")
            if not (review.get("verdict") == "pass"
                    and review.get("image_sha256") == sha
                    and set(review.get("checks", [])) == set(REVIEW_CHECKS)):
                pending.append(job["id"])
        except (ValueError, OSError, struct.error, zlib.error) as exc:
            errors.append(f"{job['id']}: {exc}")
        rows.append(row)

    width, height = plan["pixels"]
    poster_rows = []
    for index in (1, 2, 3):
        target = (a.posters or (a.plan.parent / "posters")) / f"{index:02d}.png"
        if not target.is_file():
            errors.append(f"Rendered poster {index:02d} is missing")
            continue
        try:
            actual = dimensions(target)
            if actual != (width, height):
                errors.append(f"Poster {index:02d}: expected {width}x{height}, got {actual}")
            poster_rows.append({"file": target.name, "size": list(actual), "sha256": digest(target)})
        except (ValueError, OSError) as exc:
            errors.append(f"Poster {index:02d}: {exc}")
    if a.copy:
        content = a.copy.read_text(encoding="utf-8")
        for term in BANNED:
            if term in content:
                errors.append("Unsupported claim: " + term)
        if re.search(r"(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}", content):
            errors.append("Potential leaked credential in copy")
    report = {
        "technical_pass": not errors,
        "ready_to_publish": not errors and not pending,
        "visual_review_pending": pending,
        "errors": errors,
        "backgrounds": rows,
        "posters": poster_rows,
        "paid_image_count": paid,
        "campaign": {
            "event": plan["event"],
            "date": plan["date"],
            "venue": plan["venue"],
            "offer": plan["offer"],
            "size": plan["size"],
            "styles": [v["style_label"] for v in plan["variants"]],
        },
        "limits": "Hierarchy, product fidelity, palette and safe-area balance require opening the posters. The audit checks required fields, string lengths, exact pixels, receipts and recorded review.",
    }
    save(a.plan.parent / "audit-report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
