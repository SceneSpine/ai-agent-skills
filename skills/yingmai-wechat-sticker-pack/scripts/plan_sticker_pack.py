#!/usr/bin/env python3
"""Plan a 16-cell WeChat sticker pack with one grid sheet and one hero sticker."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

STYLES = {
    "handpainted": "premium hand-painted 2D character sticker, clean thick outlines, soft flat colors, subtle paper texture",
    "vector": "clean modern vector sticker, bold uniform outlines, flat color blocks, minimal shading, crisp edges",
    "watercolor": "soft watercolor character sticker, gentle pigment edges, warm paper grain, readable silhouette",
    "pixel": "crisp pixel-art character sticker, limited palette, clean grid, no anti-aliasing blur",
}

EXPRESSIONS = [
    ("你好", "右手挥手，身体微微前倾，友好微笑"),
    ("收到", "双手举起文件/手机，认真点头"),
    ("开心", "双手比耶，眼睛弯起，轻跳"),
    ("无语", "半睁眼，头顶省略号，嘴角平直"),
    ("震惊", "瞳孔放大，双手抱头，身体后仰"),
    ("委屈", "眼角含泪，嘴角下压，抱膝"),
    ("加油", "握拳向前，额头有汗，坚定"),
    ("晚安", "抱枕头，闭眼，头顶小月亮"),
    ("吃饭", "双手捧碗，筷子夹菜，满足"),
    ("生气", "鼓腮，双手叉腰，头顶小火苗"),
    ("偷笑", "捂嘴，眼睛斜看，肩膀缩起"),
    ("疑问", "歪头，一只手挠头，头顶问号"),
    ("拒绝", "双手交叉，闭眼摇头，坚定"),
    ("抱抱", "张开双臂，身体前倾，温柔"),
    ("打工", "背电脑包，手拿咖啡，疲惫但坚持"),
    ("庆祝", "双手撒彩纸，跳起，张嘴大笑"),
]

BANNED = ("全网第一", "绝对", "100%", "永久", "包治", "零风险", "国家级", "顶级")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pack-name", required=True)
    p.add_argument("--subject", required=True, help="角色/IP 的一句话描述，例如：圆脸柯基，短腿，蜜桃臀")
    p.add_argument("--subject-ref", type=Path, required=True, help="角色参考图，用于锁主体")
    p.add_argument("--style", choices=list(STYLES), default="handpainted")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--reference-paid-count", type=int, default=1,
                   help="已经为角色参考图支付的图片数量，用于 3 张总预算核算")
    a = p.parse_args()
    if a.out.exists():
        p.error("输出目录已存在；请新建目录以保留任务历史。")
    if len(a.pack_name.strip()) < 2 or len(a.subject.strip()) < 4:
        p.error("表情包名至少 2 字，角色描述至少 4 字。")
    for term in BANNED:
        if term in a.pack_name + a.subject:
            p.error("检测到广告法绝对化词：" + term)
    ref = a.subject_ref.expanduser().resolve()
    if not ref.is_file() or ref.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        p.error("角色参考图必须是存在的 PNG/JPEG。")
    if a.reference_paid_count + 2 > 3:
        p.error("本计划包含 1 张格图 + 1 张主视觉，加上参考图会超过 3 张付费图上限。")

    caption_seen = set()
    expressions = []
    for index, (caption, gesture) in enumerate(EXPRESSIONS, 1):
        if caption in caption_seen or len(caption) > 4:
            p.error("文案必须唯一且不超过 4 字：" + caption)
        caption_seen.add(caption)
        expressions.append({"index": index, "caption": caption, "gesture": gesture})

    style_prompt = STYLES[a.style]
    sheet_prompt = (
        "Create ONE perfect 4x4 sticker sheet, a single square image divided into sixteen equal square cells "
        "separated by thin pure-white gutters. Exactly one expression per cell, read left-to-right, top-to-bottom. "
        f"Character identity lock: {a.subject}. Keep the exact same face, body shape, colors and proportions in every cell. "
        f"Style: {style_prompt}. Background must be uniform pure white (#FFFFFF) with no shadow, no gradient, no scenery. "
        "Each sticker is centered, fully visible, with generous internal margin and a clean closed silhouette for easy cutout. "
        "The sixteen expressions in order: " + " | ".join(
            f"{item['index']}. {item['caption']}: {item['gesture']}" for item in expressions
        ) + ". Do not draw any text, letters, numbers, captions, logos, watermarks or UI. "
        "No extra characters, no duplicated limbs, no cropped ears or tails. Render the sticker sheet only."
    )
    hero_prompt = (
        "Create ONE large character sticker of " + a.subject + ", expression: happy greeting, one hand waving, "
        "body slightly forward, warm smile. " + style_prompt + ". Centered on a uniform pure white (#FFFFFF) background, "
        "generous margin, clean closed silhouette, no shadow, no scenery, no text, no letters, no logo, no watermark. "
        "Same character as the reference: identical face, body shape, colors and proportions. Square 1:1 composition."
    )
    jobs = [
        {
            "id": "sheet-16",
            "kind": "sheet",
            "label": "16 宫格表情总表",
            "prompt": sheet_prompt,
            "output": "stickers-sheet.png",
            "state": "planned",
            "visual_review": None,
        },
        {
            "id": "hero",
            "kind": "hero",
            "label": "主视觉贴纸",
            "prompt": hero_prompt,
            "output": "sticker-hero.png",
            "state": "planned",
            "visual_review": None,
        },
    ]
    a.out.mkdir(parents=True)
    plan = {
        "schema_version": 1,
        "pack_name": a.pack_name,
        "subject": a.subject,
        "style": a.style,
        "style_label": STYLES[a.style],
        "ratio": "1:1",
        "grid": {"rows": 4, "cols": 4, "cell_px": 240, "gutter": "pure white"},
        "expressions": expressions,
        "reference_images": [{"role": "character-lock", "path": str(ref), "sha256": digest(ref)}],
        "reference_paid_count": a.reference_paid_count,
        "paid_image_cap": 3,
        "jobs": jobs,
    }
    save(a.out / "plan.json", plan)
    md = [
        f"# {a.pack_name} · 16 宫格微信表情包",
        "",
        f"- 角色：{a.subject}",
        f"- 风格：{STYLES[a.style]}",
        "- 规格：4×4 格图；单格导出 240×240；纯白底可抠图",
        "- 付费图预算：角色参考图 1 张 + 格图 1 张 + 主视觉 1 张 = 3 张",
        "",
        "| # | 文案 | 动作 |",
        "|---|---|---|",
    ]
    md += [f"| {item['index']:02d} | {item['caption']} | {item['gesture']} |" for item in expressions]
    md += ["", "## 生成任务", "", "- `sheet-16` → `stickers-sheet.png`", "- `hero` → `sticker-hero.png`"]
    (a.out / "pack-plan.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (a.out / "prompts.md").write_text(
        "\n\n".join(f"## {job['id']}\n\n{job['prompt']}" for job in jobs) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "plan": str((a.out / "plan.json").resolve()),
        "jobs": len(jobs),
        "paid_total_with_reference": a.reference_paid_count + len(jobs),
        "ratio": "1:1",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
