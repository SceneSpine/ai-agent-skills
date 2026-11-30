#!/usr/bin/env python3
"""Plan three commercial poster variants from one event brief with a validated info hierarchy."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

STYLES = {
    "festival": {
        "label": "节日大促",
        "palette": "deep lacquer red, warm gold, ivory",
        "mood": "celebratory but restrained, premium Chinese retail, no cheap confetti",
        "headline": "{event}，到店有礼",
        "kicker": "限时活动",
    },
    "launch": {
        "label": "新品发布",
        "palette": "near-black, acid lime, cool grey",
        "mood": "editorial product launch, hard spotlight, precision and confidence",
        "headline": "{event}，正式登场",
        "kicker": "NEW ARRIVAL",
    },
    "store": {
        "label": "门店促销",
        "palette": "cream, forest green, tomato red",
        "mood": "neighborhood shop poster, warm daylight, handmade but clean",
        "headline": "{event}，本周到店",
        "kicker": "STORE EVENT",
    },
    "course": {
        "label": "课程招生",
        "palette": "ink blue, paper white, signal orange",
        "mood": "editorial education poster, structured grid, calm authority",
        "headline": "{event}，开始报名",
        "kicker": "ENROLLMENT",
    },
    "recruitment": {
        "label": "招聘",
        "palette": "charcoal, bone white, electric blue",
        "mood": "modern studio recruitment, strong typographic grid, human but not corporate",
        "headline": "{event}，寻找同路人",
        "kicker": "WE ARE HIRING",
    },
    "opening": {
        "label": "开业",
        "palette": "terracotta, cream, deep brown",
        "mood": "new store opening, ribbon-cut energy, warm material textures",
        "headline": "{event}，正式开业",
        "kicker": "GRAND OPENING",
    },
}

BANNED = ("全网第一", "绝对", "100%", "永久", "包治", "零风险", "国家级", "顶级", "史上最低", "最终解释权")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--event", required=True, help="活动/门店/课程/招聘名称")
    p.add_argument("--date", required=True, help="活动时间，例如 12.12–12.15 / 每周六 14:00")
    p.add_argument("--venue", required=True, help="城市/门店/线上平台")
    p.add_argument("--offer", required=True, help="具体优惠/价格/赠品/报名条件")
    p.add_argument("--cta", default="到店咨询", help="单一行动号召")
    p.add_argument("--fineprint", default="数量有限，售完即止；活动详情以门店公示为准。")
    p.add_argument("--styles", nargs="+", choices=list(STYLES), default=["festival", "launch", "store"])
    p.add_argument("--product", type=Path, help="可选产品参考图，用于锁主体")
    p.add_argument("--size", choices=["1080x1440", "1080x1920"], default="1080x1440")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("输出目录已存在；请新建目录以保留任务历史。")
    styles = list(dict.fromkeys(a.styles))
    if len(styles) != 3:
        p.error("默认预算只生成 3 个风格；请选择恰好 3 个不同风格。")
    if len(a.event) < 2 or len(a.event) > 18:
        p.error("--event 请用 2–18 字。")
    if not a.date.strip() or not a.venue.strip() or not a.offer.strip():
        p.error("日期、地点、优惠/条件都是必填信息。")
    if len(a.offer) > 28 or len(a.cta) > 10 or len(a.fineprint) > 54:
        p.error("优惠/CTA/小字过长，请压缩到海报可读长度。")
    for term in BANNED:
        if term in "".join([a.event, a.offer, a.cta, a.fineprint]):
            p.error("检测到广告法高风险词：" + term)
    if re.search(r"原价\s*[¥￥]?\s*\d+", a.offer) and "现价" not in a.offer:
        p.error("出现“原价”时必须同时给出可核对的现价与条件，避免虚假比价。")
    refs = []
    if a.product:
        image = a.product.expanduser().resolve()
        if not image.is_file() or image.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            p.error("产品参考图必须是存在的 PNG/JPEG。")
        refs.append({"role": "product-lock", "path": str(image), "sha256": digest(image)})

    width, height = (int(x) for x in a.size.split("x"))
    jobs, variants = [], []
    for index, key in enumerate(styles, 1):
        style = STYLES[key]
        headline = style["headline"].format(event=a.event)
        if len(headline) > 16:
            headline = headline[:15] + "…"
        prompt = (
            f"Create one premium commercial poster background, vertical {a.size}, no text, no letters, no logo, no watermark. "
            f"Campaign: {a.event}. Offer: {a.offer}. Style: {style['mood']}. Palette: {style['palette']}. "
            "One hero subject or scene, strong depth, realistic material and lighting, cinematic color grading. "
            "Leave the lower 42% and left 55% intentionally quiet for Chinese typography and event details. "
            + ("Preserve the exact product shape, color, material and label from the reference; do not redesign it. "
               if refs else "Use an original fictional product/scene; no real brand logo or celebrity. ")
            + "No price tags, no QR codes, no UI, no collage, no extra people. Render the photograph only."
        )
        jobs.append({
            "id": f"poster-{index:02d}-{key}",
            "style": key,
            "label": style["label"],
            "prompt": prompt,
            "output": f"poster-{index:02d}.png",
            "state": "planned",
            "visual_review": None,
        })
        variants.append({
            "index": index,
            "style": key,
            "style_label": style["label"],
            "palette": style["palette"],
            "kicker": style["kicker"],
            "headline": headline,
            "subhead": a.offer,
            "date": a.date,
            "venue": a.venue,
            "cta": a.cta,
            "fineprint": a.fineprint,
        })
    a.out.mkdir(parents=True)
    plan = {
        "schema_version": 1,
        "event": a.event,
        "date": a.date,
        "venue": a.venue,
        "offer": a.offer,
        "cta": a.cta,
        "fineprint": a.fineprint,
        "size": a.size,
        "pixels": [width, height],
        "all_styles": list(STYLES),
        "selected_styles": styles,
        "reference_images": refs,
        "variants": variants,
        "jobs": jobs,
    }
    save(a.out / "plan.json", plan)
    (a.out / "copy.json").write_text(json.dumps({"variants": variants}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [f"# {a.event} · 海报三版", "", f"- 时间：{a.date}", f"- 地点：{a.venue}", f"- 优惠：{a.offer}", f"- CTA：{a.cta}", ""]
    md += ["| # | 风格 | 主标题 | 副标题 |", "|---|---|---|---|"]
    md += [f"| {v['index']} | {v['style_label']} | {v['headline']} | {v['subhead']} |" for v in variants]
    md += ["", "## 背景任务", ""] + [f"- `{j['id']}` → `{j['output']}`" for j in jobs]
    md += ["", "## 信息层级", "", "主标题 → 优惠/条件 → 时间 → 地点 → CTA → 小字。任何一项缺失都不算完整商业海报。"]
    (a.out / "poster-copy.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (a.out / "prompts.md").write_text(
        "\n\n".join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "plan": str((a.out / "plan.json").resolve()),
        "variants": len(variants),
        "pixels": [width, height],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
