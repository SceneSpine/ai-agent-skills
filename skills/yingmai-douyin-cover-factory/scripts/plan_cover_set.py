#!/usr/bin/env python3
"""Plan three high-CTR cover backgrounds and typographic variants."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

PLATFORMS = {
    "douyin": ("抖音", "3:4", 1080, 1440, "标题置左上；右侧 18% 与底部 22% 避开按钮/文案"),
    "shipinhao": ("视频号", "3:4", 1080, 1440, "标题置左上；底部 24% 留社交文案区"),
    "bilibili": ("B站", "16:9", 1920, 1080, "标题置左上；右下 12% 避开播放控件"),
}

STYLES = {
    "contrast": ("高反差大字", "hard editorial contrast, one strong subject, deep shadow and a clean bright highlight, bold graphic negative space"),
    "documentary": ("纪实电影感", "documentary cinematic still, natural window light, muted warm palette, honest texture, restrained composition"),
    "meme": ("网感贴纸", "playful editorial still with clean cutout energy, bright but controlled color, one exaggerated expression, space for sticker-like type"),
}

ANGLES = [
    ("curiosity", "悬念缺口", "为什么{a}都在{a2}？", "先给一个不合常理的结果，不解释原因。"),
    ("number", "数字清单", "{n}个{t}细节，第3个最容易被忽略", "用具体数字降低理解成本，但数字必须真实。"),
    ("contrarian", "反常识", "别再乱{t}了，先看这一秒", "用否定句打断滑动，但不要制造焦虑。"),
]

BANNED = ("全网第一", "绝对", "100%", "永久", "包治", "零风险", "国家级", "顶级", "必上热门", "保证爆")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--topic", required=True)
    p.add_argument("--audience", default="普通人")
    p.add_argument("--action", default="这件事", help="观众正在做的动作，用于悬念钩子")
    p.add_argument("--number", default="3", help="数字清单钩子的真实数字")
    p.add_argument("--style", choices=list(STYLES), default="contrast")
    p.add_argument("--platform", choices=list(PLATFORMS), default="douyin")
    p.add_argument("--face", type=Path, help="可选人物参考图，用于锁脸")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("输出目录已存在；请新建目录以保留任务历史。")
    if len(a.topic.strip()) < 2 or len(a.topic) > 18:
        p.error("--topic 请用 2–18 字的短主题。")
    if not re.fullmatch(r"[2-9]|1[0-9]", a.number):
        p.error("--number 只接受 2–19 的真实数字，不要编造夸张数据。")
    for term in BANNED:
        if term in a.topic + a.audience + a.action:
            p.error("检测到广告法/标题党高风险词：" + term)
    refs = []
    if a.face:
        face = a.face.expanduser().resolve()
        if not face.is_file() or face.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            p.error("人物参考图必须是存在的 PNG/JPEG。")
        refs.append({"role": "face-lock", "path": str(face), "sha256": digest(face)})

    platform, ratio, width, height, safe = PLATFORMS[a.platform]
    style_label, style_prompt = STYLES[a.style]
    jobs, variants = [], []
    for index, (angle, label, title_tpl, rule) in enumerate(ANGLES, 1):
        title = title_tpl.format(a=a.audience, a2=a.action, n=a.number, t=a.topic)
        if len(title) > 16:
            title = title[:15] + "…"
        subtitle = {
            "curiosity": "先说结论：坑不在价格",
            "number": "看房前 3 分钟就能排掉",
            "contrarian": "你以为的省钱，可能更贵",
        }[angle]
        subject_side = "right third" if index != 2 else "center-right"
        prompt = (
            f"Create one high-CTR vertical cover background, {ratio}, for {platform}. "
            f"Angle: {label}. Visual treatment: {style_prompt}. "
            f"Subject: a real scene about {a.topic}; one clear focal subject placed in the {subject_side}; "
            "leave the left 45% visually quiet for large Chinese typography. "
            + ("Keep the SAME adult fictional person as the face reference, identical face and hair. "
               if refs else "Use an original fictional adult subject; no real celebrity or public figure. ")
            + "No text, no letters, no numbers, no logo, no watermark, no UI, no collage. "
            "One subject, strong silhouette, readable at thumbnail size, no extra limbs. Render the photograph only."
        )
        jobs.append({
            "id": f"bg-{index:02d}-{angle}",
            "angle": angle,
            "label": label,
            "prompt": prompt,
            "output": f"bg-{index:02d}.png",
            "state": "planned",
            "visual_review": None,
        })
        variants.append({
            "index": index,
            "angle": angle,
            "angle_label": label,
            "title": title,
            "subtitle": subtitle,
            "tag": f"{a.number} 个细节" if angle == "number" else "先看这一秒",
            "cta": "点开看完整版",
            "rule": rule,
            "title_limit": 16,
        })
    a.out.mkdir(parents=True)
    plan = {
        "schema_version": 1,
        "topic": a.topic,
        "audience": a.audience,
        "platform": a.platform,
        "platform_label": platform,
        "style": a.style,
        "style_label": style_label,
        "ratio": ratio,
        "pixels": [width, height],
        "safe_zone": safe,
        "reference_images": refs,
        "variants": variants,
        "jobs": jobs,
    }
    save(a.out / "plan.json", plan)
    (a.out / "copy.json").write_text(json.dumps({"variants": variants}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [f"# {a.topic} · 封面三版", "", f"- 平台：{platform} / {ratio} / {width}×{height}", f"- 安全区：{safe}", ""]
    md += ["| # | 心理钩子 | 主标题 | 副标题 |", "|---|---|---|---|"]
    md += [f"| {v['index']} | {v['angle_label']} | {v['title']} | {v['subtitle']} |" for v in variants]
    md += ["", "## 背景任务", ""] + [f"- `{j['id']}` → `{j['output']}`" for j in jobs]
    (a.out / "cover-copy.md").write_text("\n".join(md) + "\n", encoding="utf-8")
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
