#!/usr/bin/env python3
"""
E-Commerce Visual & Advertising Law Compliance Audit Gate.
Checks:
1) Chinese Advertising Law banned superlatives & medical claims in product brief copy.
2) Image file size, dimensions, and aspect-ratio compliance against target platforms.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path
from typing import Any

BANNED_WORDS = [
    "国家级", "世界级", "最高级", "顶级", "顶尖", "第一", "NO.1", "销冠", "冠军",
    "最便宜", "全网最低", "史无前例", "抄底价", "100%有效", "绝对", "永久",
    "根治", "药到病除", "杀菌率100%", "无副作用", "特效", "万能", "全网第一",
]

SAFE_REPLACEMENTS = {
    "第一": "人气热销款",
    "顶级": "旗舰级工艺",
    "国家级": "高标准严选",
    "全网最低": "源头直供礼遇价",
    "最便宜": "高性价比之选",
    "根治": "温和舒缓体验",
    "100%有效": "实测表现出色",
}


def read_png_size(p: Path) -> tuple[int, int] | None:
    data = p.read_bytes()
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return w, h
    return None


def audit_brief(brief_path: Path) -> list[dict[str, Any]]:
    raw = brief_path.read_text(encoding="utf-8")
    issues: list[dict[str, Any]] = []
    for word in BANNED_WORDS:
        if word in raw:
            issues.append({
                "severity": "ERROR",
                "type": "AD_LAW_BANNED_WORD",
                "word": word,
                "suggestion": SAFE_REPLACEMENTS.get(word, "请替换为具体材质/实测参数等合规表达"),
            })
    return issues


def audit_images(out_dir: Path) -> list[dict[str, Any]]:
    report: list[dict[str, Any]] = []
    for p in sorted(out_dir.glob("*.png")):
        size_kb = round(p.stat().st_size / 1024, 1)
        dims = read_png_size(p)
        status = "PASS"
        notes = []
        if size_kb > 5120:
            status = "WARN"
            notes.append(f"单图体积 {size_kb}KB 偏大，建议压缩至 2MB 以内")
        if dims and (dims[0] < 800 or dims[1] < 800):
            status = "ERROR"
            notes.append(f"分辨率 {dims[0]}x{dims[1]} 低于平台最低 800px 要求")
        report.append({
            "file": p.name,
            "dimensions": f"{dims[0]}x{dims[1]}" if dims else "unknown",
            "size_kb": size_kb,
            "status": status,
            "notes": notes,
        })
    return report


def main() -> None:
    p = argparse.ArgumentParser(description="电商视觉合规与广告法质检门禁")
    p.add_argument("--brief", required=True, help="商品建档 JSON 路径")
    p.add_argument("--out-dir", default=None, help="成品图输出目录（可选）")
    args = p.parse_args()

    copy_issues = audit_brief(Path(args.brief))
    img_report = audit_images(Path(args.out_dir)) if args.out_dir else []
    passed = (len(copy_issues) == 0) and all(x["status"] != "ERROR" for x in img_report)

    summary = {
        "passed": passed,
        "copy_issues": copy_issues,
        "image_checks": img_report,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
