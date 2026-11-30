#!/usr/bin/env python3
"""Compile a pasted story into a character-locked comic-drama panel plan."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

GENRES = {
    "romance": ("都市情感", "克制的暧昧、眼神拉扯、雨夜与暖光，避免甜腻滤镜"),
    "revenge": ("逆袭复仇", "冷峻权力空间、强对比侧光、克制愤怒，避免血腥"),
    "suspense": ("悬疑反转", "低照度、遮挡构图、冷绿阴影，线索可见但不解释"),
    "fantasy": ("东方奇幻", "雾气、金线、古建筑层次，奇幻但不堆砌特效"),
    "healing": ("治愈成长", "清晨自然光、柔软材质、留白，情绪温暖但不滥情"),
}

STYLES = {
    "japanese": ("日漫电影感", "refined Japanese cinematic comic illustration, clean linework, soft cel shading, expressive eyes, detailed backgrounds"),
    "chinese": ("国漫电影感", "contemporary Chinese comic illustration, ink-influenced linework, rich matte colors, cinematic lighting, elegant architecture"),
    "cinematic": ("电影分镜感", "cinematic storyboard illustration, photoreal lighting with painterly finish, shallow depth of field, restrained color script"),
}

PANEL_GRAMMAR = [
    ("establish", "建立镜头", "Wide establishing shot. Show place, time and the power relationship in one readable composition.", "环境声 / 雨声"),
    ("inciting", "触发事件", "Medium shot at the exact moment the routine breaks. One visible action changes the situation.", "门响 / 纸张落地"),
    ("reaction", "反应特写", "Close-up on the protagonist's eyes and hands. Hold the emotion; do not explain it in the image.", "呼吸停顿"),
    ("escalation", "冲突升级", "Diagonal two-shot with clear foreground/background separation. The antagonist controls the frame.", "低频压迫"),
    ("reveal", "信息揭示", "Insert or over-shoulder shot revealing the evidence. The object must be legible without text.", "纸张展开"),
    ("cliffhanger", "钩子收尾", "Unfinished action in the final panel. Leave negative space for a speech bubble and next-episode tag.", "突然静音"),
]

BANNED = ("全网第一", "绝对", "100%", "永久", "包治", "零风险", "国家级", "顶级", " guaranteed")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？!?；;])\s*|\n+", text.strip())
    return [p.strip() for p in parts if len(p.strip()) >= 4]


def parse_characters(raw: str) -> list[dict]:
    characters = []
    for chunk in re.split(r"[;；]\s*", raw.strip()):
        if not chunk:
            continue
        if "：" in chunk:
            name, traits = chunk.split("：", 1)
        elif ":" in chunk:
            name, traits = chunk.split(":", 1)
        else:
            raise ValueError("角色格式应为「姓名：年龄/发型/服装/性格」，用分号分隔多个角色。")
        traits = [t.strip() for t in re.split(r"[,，/、]", traits) if t.strip()]
        if len(traits) < 3:
            raise ValueError(f"角色 {name} 至少需要 3 个可视特征（发型、服装、体态/性格）。")
        characters.append({"name": name.strip(), "traits": traits[:6]})
    if len(characters) < 2:
        raise ValueError("至少提供两个角色，才能建立关系冲突。")
    if len({c["name"] for c in characters}) != len(characters):
        raise ValueError("角色姓名不能重复。")
    return characters


def dialogue_from(text: str, limit: int = 18) -> str:
    quoted = re.findall(r"[“\"「]([^”\"」]{2,40})[”\"」]", text)
    if quoted:
        line = quoted[0]
    else:
        line = re.sub(r"^[^，。！？]*[，。！？]", "", text).strip() or text
    line = re.sub(r"\s+", " ", line)
    return line if len(line) <= limit else line[: limit - 1] + "…"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--story", help="一段小说/故事文本")
    p.add_argument("--story-file", type=Path)
    p.add_argument("--title", required=True)
    p.add_argument("--genre", choices=list(GENRES), default="romance")
    p.add_argument("--style", choices=list(STYLES), default="japanese")
    p.add_argument("--characters", required=True, help="Agent 从文本提炼的可视角色设定：姓名：特征1/特征2/特征3；...")
    p.add_argument("--lead", help="主角姓名；默认第一个角色")
    p.add_argument("--character-ref", type=Path, help="可选角色设定图，用于锁脸与服装")
    p.add_argument("--panels", type=int, choices=(4, 6), default=6)
    p.add_argument("--keyframes", type=int, choices=(3, 4, 6), default=3,
                   help="实际生成的关键帧数量；受 3 张付费图预算限制，默认 3 张代表性镜头")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("输出目录已存在；请新建目录以保留任务历史。")
    if not a.story and not a.story_file:
        p.error("需要 --story 或 --story-file")
    story = a.story or a.story_file.expanduser().read_text(encoding="utf-8")
    if len(story.strip()) < 40:
        p.error("故事太短，至少 40 个字才能拆出冲突与钩子。")
    for term in BANNED:
        if term in story + a.title:
            p.error("检测到广告法/夸大风险词：" + term)
    characters = parse_characters(a.characters)
    lead = a.lead or characters[0]["name"]
    if lead not in {c["name"] for c in characters}:
        p.error("--lead 必须是角色设定中的姓名。")
    refs = []
    if a.character_ref:
        image = a.character_ref.expanduser().resolve()
        if not image.is_file() or image.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            p.error("角色参考图必须是存在的 PNG/JPEG。")
        refs.append({"role": "character-lock", "path": str(image), "sha256": digest(image)})

    chunks = sentences(story)
    grammar = PANEL_GRAMMAR[: a.panels]
    bible = "；".join(f"{c['name']}：{'、'.join(c['traits'])}" for c in characters)
    style_label, style_prompt = STYLES[a.style]
    genre_label, genre_prompt = GENRES[a.genre]
    jobs = []
    panels = []
    selected = {
        3: {1, 3, min(6, len(grammar))},
        4: {1, 3, 5, min(6, len(grammar))},
        6: {1, 2, 3, 4, 5, 6},
    }[a.keyframes]
    for index, (beat, label, shot, sfx) in enumerate(grammar, 1):
        start = int((index - 1) * len(chunks) / len(grammar))
        end = int(index * len(chunks) / len(grammar))
        excerpt = " ".join(chunks[start:max(start + 1, end)])
        speaker = lead if index not in (4,) else characters[-1]["name"]
        line = dialogue_from(excerpt)
        prompt = (
            f"Create one cinematic comic-drama panel, vertical 3:4, panel {index} of {len(grammar)}. "
            f"Genre: {genre_label}. Visual treatment: {style_prompt}. {shot} "
            f"Character bible (must remain consistent across all panels): {bible}. "
            f"Lead character: {lead}. Story beat: {excerpt[:90]}. "
            "Composition must leave a clean empty area for a Chinese speech bubble; do not draw any text, "
            "letters, logos, UI or watermark. No collage, no panel borders, no extra people beyond the named cast. "
            "Keep faces, hair, outfits and body proportions identical to the character reference. "
            "Realistic anatomy, expressive but restrained acting, detailed environment, no gore."
        )
        if index in selected:
            jobs.append({
                "id": f"panel-{index:02d}",
                "beat": beat,
                "label": label,
                "speaker": speaker,
                "dialogue": line,
                "sfx": sfx,
                "prompt": prompt,
                "output": f"panel-{index:02d}.png",
                "state": "planned",
                "visual_review": None,
            })
        panels.append({
            "index": index,
            "beat": beat,
            "label": label,
            "shot": shot,
            "speaker": speaker,
            "dialogue": line,
            "sfx": sfx,
        })
    a.out.mkdir(parents=True)
    plan = {
        "schema_version": 1,
        "title": a.title,
        "story": story.strip(),
        "genre": a.genre,
        "genre_label": genre_label,
        "style": a.style,
        "style_label": style_label,
        "characters": characters,
        "lead": lead,
        "ratio": "3:4",
        "panel_count": len(panels),
        "keyframe_count": len(jobs),
        "reference_images": refs,
        "panels": panels,
        "jobs": jobs,
    }
    save(a.out / "plan.json", plan)
    md = [f"# {a.title} · {genre_label}漫剧分镜", "", f"- 画风：{style_label}", f"- 主角：{lead}", f"- 角色：{bible}", ""]
    md += ["| 镜 | 叙事任务 | 角色 | 台词 | 音效 |", "|---|---|---|---|---|"]
    for panel in panels:
        md.append(f"| {panel['index']:02d} | {panel['label']} | {panel['speaker']} | {panel['dialogue']} | {panel['sfx']} |")
    md += ["", "## 角色一致性锁", "", bible, "", "所有镜头必须保持同一发型、服装、年龄感与体态；换镜不换人。"]
    (a.out / "storyboard.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (a.out / "prompts.md").write_text(
        "\n\n".join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "plan": str((a.out / "plan.json").resolve()),
        "storyboard": str((a.out / "storyboard.md").resolve()),
        "panels": len(jobs),
        "ratio": "3:4",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
