#!/usr/bin/env python3
"""
Xiaohongshu Shadowban, Ad-Law, AI-Flavor & 3:4 Resolution Audit Gate.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path
from typing import Any

SHADOWBAN_WORDS = [
    "加微信", "加V", "V信", "vx", "微信号", "二维码", "私信领", "私聊发",
    "公众号", "淘宝店", "拼多多链接", "扣扣", "QQ群",
    "第一", "全网第一", "国家级", "最高级", "顶级", "最便宜", "全网最低",
    "100%有效", "绝对", "永久", "根治", "药到病除", "无副作用",
]

AI_CLICHES = [
    "总而言之", "综上所述", "值得注意的是", "不可否认的是", "显而易见",
    "由此可见", "赋能", "抓手", "闭环生态", "深度剖析", "全方位革新",
]


def read_png_size(p: Path) -> tuple[int, int] | None:
    data = p.read_bytes()
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    return None


def main() -> None:
    p = argparse.ArgumentParser(description="小红书限流违禁词、去 AI 味与 3:4 尺寸质检门禁")
    p.add_argument("--deck", required=True, help="deck.json 路径")
    p.add_argument("--out-dir", default=None, help="成品图输出目录（可选）")
    args = p.parse_args()

    deck_path = Path(args.deck)
    raw = deck_path.read_text(encoding="utf-8")
    deck = json.loads(raw)

    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []

    title = str(deck.get("title", ""))
    if len(title) > 20:
        errors.append({"type": "TITLE_TOO_LONG", "length": len(title), "limit": 20, "title": title})

    for w in SHADOWBAN_WORDS:
        if w in raw:
            errors.append({"type": "XHS_SHADOWBAN_WORD", "word": w, "hint": "高风险限流/违禁词，必须删除或替换为自然表达"})

    for c in AI_CLICHES:
        if c in raw:
            warnings.append({"type": "AI_CLICHE_DETECTED", "word": c, "hint": "建议替换为口语化真实表达，去除 AI 味"})

    img_checks: list[dict[str, Any]] = []
    if args.out_dir:
        for img in sorted(Path(args.out_dir).glob("*.png")):
            dims = read_png_size(img)
            size_kb = round(img.stat().st_size / 1024, 1)
            ok = (dims == (1080, 1440))
            if not ok:
                errors.append({"type": "WRONG_DIMENSIONS", "file": img.name, "actual": dims, "expected": (1080, 1440)})
            img_checks.append({"file": img.name, "dimensions": f"{dims[0]}x{dims[1]}" if dims else "unknown", "size_kb": size_kb, "ok": ok})

    result = {
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "image_checks": img_checks,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
