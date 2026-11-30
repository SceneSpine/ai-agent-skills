#!/usr/bin/env python3
"""Audit sticker sheet, 240px cells, pack metadata and visual review."""
from __future__ import annotations

import argparse
import json
import re
import struct
import zlib
from pathlib import Path

CHECKS = {
    "sheet": ["grid", "consistency", "background", "cutout"],
    "sheet-16": ["grid", "consistency", "background", "cutout"],
    "hero": ["character", "expression", "cleanedge", "composition"],
}
BANNED = ("全网第一", "绝对", "100%", "永久", "包治", "零风险", "国家级", "顶级")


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
    p.add_argument("--checks", nargs="+")
    p.add_argument("--copy", type=Path)
    p.add_argument("--cells", type=Path, help="Optional directory of rendered 240px cells")
    p.add_argument("--allow-unreviewed", action="store_true")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    if a.review_job:
        matches = [j for j in plan["jobs"] if j["id"] == a.review_job]
        if not matches or not a.verdict or not a.notes:
            p.error("Review requires an existing job, verdict and notes")
        required = CHECKS[matches[0]["kind"]]
        if set(a.checks or []) != set(required):
            p.error("Review checks must be exactly: " + " ".join(required))
        image = a.plan.parent / matches[0]["output"]
        dimensions(image)
        matches[0]["visual_review"] = {
            "verdict": a.verdict,
            "checks": a.checks,
            "notes": a.notes,
            "image_sha256": digest(image),
            "review_type": "agent-or-human-visual-comparison",
        }
        save(a.plan, plan)

    errors, pending, rows = [], [], []
    if len(plan.get("expressions", [])) != 16:
        errors.append("A WeChat pack requires exactly 16 expressions.")
    captions = [item["caption"] for item in plan.get("expressions", [])]
    if len(set(captions)) != len(captions) or any(len(c) > 4 for c in captions):
        errors.append("Captions must be unique and at most 4 Chinese characters.")
    if plan.get("grid") != {"rows": 4, "cols": 4, "cell_px": 240, "gutter": "pure white"}:
        errors.append("Grid contract must be 4x4 at 240 px cells on pure white.")
    paid = int(plan.get("reference_paid_count", 0)) + sum(1 for j in plan["jobs"] if j["state"] == "succeeded" and j.get("credits"))
    if paid > 3:
        errors.append(f"Paid image count {paid} exceeds the 3-image cap.")
    if len(plan["jobs"]) != 2:
        errors.append("Plan must contain exactly one sheet and one hero job.")

    seen = set()
    for job in plan["jobs"]:
        target = a.plan.parent / job["output"]
        row = {"job": job["id"], "kind": job["kind"], "state": job["state"]}
        try:
            if job["state"] != "succeeded":
                raise ValueError("Output not completed")
            width, height = dimensions(target)
            row["size"] = [width, height]
            if min(width, height) < 900 or abs(width / height - 1) > 0.02:
                raise ValueError("Require square image with short edge >= 900 px")
            sha = digest(target)
            if sha in seen:
                raise ValueError("Duplicate image reused for another job")
            seen.add(sha)
            if job.get("sha256") != sha:
                raise ValueError("Output changed after generation/import")
            if not (job.get("task_id") or job.get("external_receipt")):
                raise ValueError("Missing actual generation receipt")
            review = job.get("visual_review") or {}
            if review.get("verdict") == "fail":
                raise ValueError("Visual review rejected this image")
            if not (review.get("verdict") == "pass"
                    and review.get("image_sha256") == sha
                    and set(review.get("checks", [])) == set(CHECKS[job["kind"]])):
                pending.append(job["id"])
        except (ValueError, OSError, struct.error, zlib.error) as exc:
            errors.append(f"{job['id']}: {exc}")
        rows.append(row)

    cell_dir = a.cells or (a.plan.parent / "stickers")
    cells = sorted(cell_dir.glob("*.png")) if cell_dir.is_dir() else []
    cell_rows = []
    if len(cells) != 16:
        errors.append(f"Expected 16 extracted 240x240 cells, found {len(cells)}")
    for cell in cells[:16]:
        try:
            width, height = dimensions(cell)
            if (width, height) != (240, 240):
                errors.append(f"{cell.name}: expected 240x240, got {width}x{height}")
            cell_rows.append({"file": cell.name, "size": [width, height], "sha256": digest(cell)})
        except (ValueError, OSError) as exc:
            errors.append(f"{cell.name}: {exc}")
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
        "cells": cell_rows,
        "paid_image_count": paid,
        "pack": {
            "name": plan["pack_name"],
            "subject": plan["subject"],
            "style": plan["style"],
            "expressions": captions,
            "grid": plan["grid"],
        },
        "limits": "Grid regularity, cutout cleanliness and expression accuracy require opening the sheet and cells. The audit verifies dimensions, counts, receipts and recorded review.",
    }
    save(a.plan.parent / "audit-report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
