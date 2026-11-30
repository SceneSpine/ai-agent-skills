#!/usr/bin/env python3
"""Audit comic panels for format, character bible, dialogue and visual review."""
from __future__ import annotations

import argparse
import json
import re
import struct
import zlib
from pathlib import Path

REVIEW_CHECKS = ["character", "storybeat", "composition", "continuity"]
BANNED = ("全网第一", "绝对", "100%有效", "永久", "包治", "零风险", "国家级", "顶级", " guaranteed")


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
    p.add_argument("--allow-unreviewed", action="store_true")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    if a.review_job:
        matches = [j for j in plan["jobs"] if j["id"] == a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(REVIEW_CHECKS):
            p.error("Review requires an existing panel, verdict, notes and all four checks")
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
    if len(plan.get("characters", [])) < 2:
        errors.append("At least two characters are required for a relationship conflict.")
    if plan.get("panel_count", 0) < 4:
        errors.append("The storyboard must contain at least four panels.")
    if len(plan.get("jobs", [])) < 3:
        errors.append("At least three generated keyframes are required for evidence.")
    for panel in plan.get("panels", []):
        if len(panel.get("dialogue", "")) > 18:
            errors.append(f"Panel {panel['index']}: dialogue exceeds 18 characters.")
        if not panel.get("sfx"):
            errors.append(f"Panel {panel['index']}: missing sound cue.")
    if not any("…" in panel.get("dialogue", "") or "？" in panel.get("dialogue", "")
               or "！" in panel.get("dialogue", "") for panel in plan.get("panels", [])):
        errors.append("The final panel needs an open question, exclamation or unfinished line.")

    seen = set()
    for job in plan["jobs"]:
        target = a.plan.parent / job["output"]
        row = {"job": job["id"], "state": job["state"]}
        try:
            if job["state"] != "succeeded":
                raise ValueError("Output not completed")
            width, height = dimensions(target)
            row["size"] = [width, height]
            if min(width, height) < 720 or abs(width / height - 0.75) > 0.02:
                raise ValueError("Require 3:4 panel with short edge >= 720 px")
            sha = digest(target)
            if sha in seen:
                raise ValueError("Duplicate image reused across panels")
            seen.add(sha)
            if job.get("sha256") != sha:
                raise ValueError("Output changed after generation/import")
            if not (job.get("task_id") or job.get("external_receipt")):
                raise ValueError("Missing actual generation receipt")
            review = job.get("visual_review") or {}
            if review.get("verdict") == "fail":
                raise ValueError("Visual review rejected this panel")
            if not (review.get("verdict") == "pass"
                    and review.get("image_sha256") == sha
                    and set(review.get("checks", [])) == set(REVIEW_CHECKS)):
                pending.append(job["id"])
        except (ValueError, OSError, struct.error, zlib.error) as exc:
            errors.append(f"{job['id']}: {exc}")
        rows.append(row)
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
        "images": rows,
        "story": {
            "title": plan["title"],
            "genre": plan["genre_label"],
            "style": plan["style_label"],
            "panels_planned": plan["panel_count"],
            "keyframes_generated": len(plan["jobs"]),
            "characters": plan["characters"],
            "lead": plan["lead"],
        },
        "limits": "Character identity, expression and continuity across panels require real visual comparison. This audit does not auto-recognize faces or costumes.",
    }
    save(a.plan.parent / "audit-report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
