#!/usr/bin/env python3
"""Audit palette contrast, type system, logo-grid evidence, raster provenance and copy."""
from __future__ import annotations
import argparse, colorsys, hashlib, json, re, struct
from pathlib import Path

CHECKS = ["mark", "palette", "type", "mockup", "consistency"]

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

def luminance(value: str) -> float:
    def channel(v: int) -> float:
        x = v / 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = (int(value[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)

def contrast(a: str, b: str) -> float:
    values = sorted((luminance(a), luminance(b)), reverse=True)
    return (values[0] + 0.05) / (values[1] + 0.05)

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
            p.error("Review requires the job, verdict, notes and all five VI checks.")
        job = matches[0]
        image = a.plan.parent / job["output"]
        dimensions(image)
        job["visual_review"] = {"verdict": a.verdict, "checks": a.checks, "notes": a.notes,
                                "image_sha256": digest(image), "review_type": "agent-or-human-art-direction"}
        a.plan.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    errors, pending, images = [], [], []
    palette = {item["role"]: item["hex"] for item in plan["palette"]}
    for role in ("Ink", "Primary", "Surface", "Accent", "Signal"):
        if role not in palette:
            errors.append("Palette role missing: " + role)
    if not errors:
        required = [("Ink", "Surface", 7.0), ("Ink", "Primary", 4.5)]
        for fg, bg, minimum in required:
            ratio = contrast(palette[fg], palette[bg])
            if ratio < minimum:
                errors.append(f"Contrast {fg}/{bg}={ratio:.2f}, need {minimum:.1f}")
        accent_ratio = max(contrast(palette["Ink"], palette["Accent"]),
                           contrast(palette["Surface"], palette["Accent"]))
        if accent_ratio < 4.5:
            errors.append(f"Accent needs 4.5:1 with either ink or surface; best is {accent_ratio:.2f}")
        hues = []
        for hex_value in palette.values():
            r, g, b = (int(hex_value[i:i + 2], 16) / 255 for i in (1, 3, 5))
            h, _, _ = colorsys.rgb_to_hls(r, g, b)
            hues.append(h * 360)
        if len(set(round(h) for h in hues)) < 4:
            errors.append("Palette lacks enough functional separation")
    if plan["logo_grid"].get("columns") != 8 or plan["logo_grid"].get("unit") != 8:
        errors.append("Logo grid must be an explicit 8-column, 8-unit construction")
    if not plan["typography"].get("chinese") or not plan["typography"].get("english"):
        errors.append("Chinese/English type pairing is incomplete")
    seen = set()
    for job in plan["jobs"]:
        image = a.plan.parent / job["output"]
        row = {"job": job["id"], "kind": job["kind"], "state": job["state"]}
        try:
            if job["state"] != "succeeded":
                raise ValueError("Mockup not completed")
            w, h = dimensions(image)
            row["size"] = [w, h]
            if min(w, h) < 768 or abs(w / h - 1) > 0.015:
                raise ValueError("VI mockups must be square, >=768px")
            sha = digest(image)
            if sha in seen:
                raise ValueError("Duplicate mockup")
            seen.add(sha)
            if sha != job.get("sha256"):
                raise ValueError("Mockup changed after generation")
            if not (job.get("task_id") or job.get("external_receipt")):
                raise ValueError("Missing generation receipt")
            review = job.get("visual_review") or {}
            if review.get("verdict") == "fail":
                raise ValueError("Art-direction review failed")
            if not (review.get("verdict") == "pass" and review.get("image_sha256") == sha
                    and set(review.get("checks", [])) == set(CHECKS)):
                pending.append(job["id"])
        except (ValueError, OSError, struct.error) as exc:
            errors.append(f"{job['id']}: {exc}")
        images.append(row)
    if a.copy:
        text = a.copy.read_text(encoding="utf-8")
        banned = ["包过商标", "百分百注册成功", "绝对唯一", "国际第一", "顶级设计大师", "永久免费"]
        errors.extend("Unsupported claim: " + term for term in banned if term in text)
        if re.search(r"(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}", text):
            errors.append("Credential-like string found in copy")
    report = {"technical_pass": not errors, "ready_to_publish": not errors and not pending,
              "visual_review_pending": sorted(set(pending)), "errors": errors, "images": images,
              "contrast": {f"{a}/{b}": round(contrast(palette[a], palette[b]), 2)
                           for a, b in (("Ink", "Surface"), ("Ink", "Primary"), ("Surface", "Accent"))} if not errors else {},
              "limits": "Contrast, grid, dimensions and provenance are automated. Originality, mark quality and mockup realism require visual review and trademark search."}
    (a.plan.parent / "audit-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
