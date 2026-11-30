#!/usr/bin/env python3
"""Audit Amazon 7-slot images, pure-white hero, copy policy and provenance."""
from __future__ import annotations
import argparse, hashlib, json, re, struct, zlib
from pathlib import Path

CHECKS = ["product", "composition", "realism", "policy", "consistency"]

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
            i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    raise ValueError("Unsupported/corrupt raster")

def read_png_rgba(path: Path):
    b = path.read_bytes()
    if not b.startswith(b"\x89PNG\r\n\x1a\n"):
        return None
    offset, width, height, color_type, bit_depth, interlace = 8, 0, 0, 0, 0, 0
    compressed = []
    while offset + 12 <= len(b):
        n = struct.unpack(">I", b[offset:offset + 4])[0]
        typ = b[offset + 4:offset + 8]
        payload = b[offset + 8:offset + 8 + n]
        if typ == b"IHDR":
            width, height, bit_depth, color_type, _, _, interlace = struct.unpack(">IIBBBBB", payload)
        elif typ == b"IDAT":
            compressed.append(payload)
        elif typ == b"IEND":
            break
        offset += 12 + n
    if bit_depth != 8 or interlace != 0 or color_type not in (2, 6):
        return None
    channels = 4 if color_type == 6 else 3
    raw = zlib.decompress(b"".join(compressed))
    stride = width * channels
    rows, prev, pos = [], bytearray(stride), 0
    for _ in range(height):
        ft = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if ft == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 255
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif ft == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif ft == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                c = prev[i - channels] if i >= channels else 0
                p = a + prev[i] - c
                pa, pb, pc = abs(p - a), abs(p - prev[i]), abs(p - c)
                pr = a if pa <= pb and pa <= pc else (prev[i] if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        elif ft != 0:
            raise ValueError("Unsupported PNG filter")
        rows.append(line)
        prev = line
    return width, height, channels, rows

def white_stats(path: Path) -> dict:
    decoded = read_png_rgba(path)
    if not decoded:
        raise ValueError("Main image must be an 8-bit PNG for exact white audit")
    width, height, channels, rows = decoded
    corners = []
    for x, y in ((0, 0), (width - 1, 0), (0, height - 1), (width - 1, height - 1)):
        px = rows[y][x * channels:x * channels + 3]
        corners.append(list(px))
    white = 0
    edge_white = edge_total = 0
    band = max(2, min(width, height) // 50)
    for y, row in enumerate(rows):
        for x in range(width):
            i = x * channels
            r, g, b = row[i], row[i + 1], row[i + 2]
            if min(r, g, b) == 255:
                white += 1
            if x < band or x >= width - band or y < band or y >= height - band:
                edge_total += 1
                if min(r, g, b) == 255:
                    edge_white += 1
    return {"corners": corners, "white_ratio": round(white / (width * height), 4),
            "edge_white_ratio": round(edge_white / max(1, edge_total), 4),
            "exact_corners": all(c == [255, 255, 255] for c in corners)}

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--review-job")
    p.add_argument("--verdict", choices=["pass", "fail"])
    p.add_argument("--checks", nargs="+", choices=CHECKS)
    p.add_argument("--notes")
    p.add_argument("--allow-unreviewed", action="store_true")
    p.add_argument("--slots-dir", type=Path, help="Directory containing slot-01.png … slot-07.png")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    if a.review_job:
        matches = [j for j in plan["jobs"] if j["id"] == a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error("Review requires job, verdict, notes and all five Amazon checks.")
        job = matches[0]
        image = a.plan.parent / job["output"]
        dimensions(image)
        job["visual_review"] = {"verdict": a.verdict, "checks": a.checks, "notes": a.notes,
                                "image_sha256": digest(image), "review_type": "agent-or-human-listing-review"}
        a.plan.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    errors, pending, warnings, sources, slots = [], [], [], [], []
    ref = plan["reference_images"][0]
    try:
        if digest(Path(ref["path"])) != ref["sha256"]:
            errors.append("Product reference changed after planning")
    except OSError:
        errors.append("Product reference missing")
    seen = set()
    for job in plan["jobs"]:
        image = a.plan.parent / job["output"]
        row = {"job": job["id"], "slot": job["slot"], "state": job["state"]}
        try:
            if job["state"] != "succeeded":
                raise ValueError("Source image not completed")
            w, h = dimensions(image)
            row["size"] = [w, h]
            if min(w, h) < 768 or abs(w / h - 1) > 0.015:
                raise ValueError("Source images must be square >=768")
            sha = digest(image)
            if sha in seen:
                raise ValueError("Duplicate source image")
            seen.add(sha)
            if sha != job.get("sha256"):
                raise ValueError("Source changed after generation")
            if not (job.get("task_id") or job.get("external_receipt")):
                raise ValueError("Missing task receipt")
            review = job.get("visual_review") or {}
            if review.get("verdict") == "fail":
                raise ValueError("Listing review failed")
            if not (review.get("verdict") == "pass" and review.get("image_sha256") == sha
                    and set(review.get("checks", [])) == set(CHECKS)):
                pending.append(job["id"])
        except (ValueError, OSError, struct.error, zlib.error) as exc:
            errors.append(f"{job['id']}: {exc}")
        sources.append(row)
    slot_root = a.slots_dir or (a.plan.parent / "slots")
    if not a.slots_dir and not slot_root.is_dir():
        slot_root = a.plan.parent / "render" / "slots"
    for slot in plan["slots"]:
        path = slot_root / f"slot-{slot['slot']:02d}.png"
        row = {"slot": slot["slot"], "kind": slot["kind"]}
        try:
            w, h = dimensions(path)
            row["size"] = [w, h]
            if w != 1000 or h != 1000:
                raise ValueError("Every Amazon slot must be exactly 1000x1000")
            if slot["slot"] == 1:
                stats = white_stats(path)
                row["white"] = stats
                if not stats["exact_corners"] or stats["edge_white_ratio"] < 0.98:
                    raise ValueError("Main hero is not a pure RGB(255,255,255) background")
        except (ValueError, OSError, struct.error, zlib.error) as exc:
            errors.append(f"slot-{slot['slot']:02d}: {exc}")
        slots.append(row)
    listing = plan["listing"]
    if len(listing["title"]) > 200:
        errors.append("Title exceeds 200 characters")
    if len(listing["bullets"]) != 5:
        errors.append("Exactly five bullets are required")
    for bullet in listing["bullets"]:
        if len(bullet) > 500:
            errors.append("Bullet exceeds 500 characters")
    all_copy = " ".join([listing["title"], listing["description"]] + listing["bullets"])
    banned = [r"\bbest[- ]?seller\b", r"#1\b", r"\bFDA approved\b", r"\bcures?\b", r"\bguaranteed\b",
              r"Amazon's Choice", r"\b100% leak[- ]?proof\b", r"\bforever\b"]
    for pattern in banned:
        if re.search(pattern, all_copy, re.I):
            errors.append("Prohibited/unsupported claim: " + pattern)
    if len(plan["slots"]) != 7:
        errors.append("Seven listing slots are required")
    claims = plan.get("claims_policy") or {}
    if not claims:
        errors.append("Missing claims_policy; unverified defaults are not allowed")
    elif not claims.get("seller_verified"):
        unsafe = " ".join(
            [listing.get("title", ""), listing.get("description", "")]
            + [b for b in listing.get("bullets", []) if not any(x in b.lower() for x in ("to be confirmed", "not asserted", "seller", "visible form", "confirm"))]
            + [str(plan.get(k, "")) for k in ("capacity", "dimensions", "material")]
            + [str(x) for x in plan.get("box_contents", [])]
        )
        for pattern in (r"\b\d+(?:\.\d+)?\s*(?:ml|oz|cm|mm)\b", r"\binsulated\b", r"stainless\s+steel",
                        r"double[- ]wall", r"leak[- ]?resistant", r"cup[- ]?holder", r"quick[- ]?start",
                        r"保温", r"不锈钢", r"防漏", r"杯架", r"开箱卡"):
            if re.search(pattern, unsafe, re.I):
                errors.append("Unverified claim/default remains in copy: " + pattern)
        if not claims.get("placeholder_fields"):
            errors.append("Unverified draft must expose placeholder_fields")
        warnings.append("Draft contains to-be-confirmed fields; publication is not ready until seller supplies verified facts.")
    elif not claims.get("ready_for_publication"):
        warnings.append("Seller-verified copy still contains placeholder fields.")
    claims_ready = bool(claims.get("ready_for_publication")) if claims else False
    report = {"technical_pass": not errors, "ready_to_publish": not errors and not pending and claims_ready,
              "visual_review_pending": sorted(set(pending)), "paid_source_count": len(plan["jobs"]),
              "errors": errors, "warnings": warnings, "sources": sources, "slots": slots,
              "claims_policy": claims,
              "limits": "Pixel checks prove exact white borders and dimensions. Product identity, scale, truthfulness and Amazon policy still require human/Agent visual and legal review."}
    (a.plan.parent / "audit-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
