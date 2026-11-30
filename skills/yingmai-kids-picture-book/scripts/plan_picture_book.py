#!/usr/bin/env python3
"""Plan a 12-spread bilingual picture book and two reference-locked sample illustrations."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

STYLES = {
    "watercolor": "soft watercolor picture-book illustration, warm paper grain, gentle pigment edges, luminous but calm palette",
    "pixar": "cinematic 3D picture-book illustration, soft global illumination, rounded forms, expressive but not exaggerated faces",
    "papercut": "layered paper-cut picture-book illustration, tactile paper edges, soft shadows, restrained palette",
}

AGE_WORDS = {
    3: 18,
    4: 22,
    5: 26,
    6: 30,
}

BANNED = ("全网第一", "绝对", "100%", "永久", "包治", "零风险", "国家级", "顶级", "死亡", "血", "杀")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def pages(name: str, name_en: str, setting: str, setting_en: str, problem: str, problem_en: str,
          companion: str, companion_en: str, magic: str, magic_en: str) -> list[dict]:
    return [
        ("cover", f"{name} 与{magic}", f"{name_en} and the {magic_en}", f"封面：{name} 在{setting}门口，手里拿着{magic}，{companion}从身后探头。"),
        ("dedication", f"这本书送给{name}。", f"This book belongs to {name_en}.", f"扉页：一本摊开的书，{name}的名字写在扉页，旁边有一片小叶子。"),
        ("home", f"{name}住在{setting}。", f"{name_en} lives in {setting_en}.", f"建立镜头：{name}在{setting}里吃早餐，窗外有柔和的光。"),
        ("problem", f"到了晚上，{name}有点害怕{problem}。", f"At night, {name_en} feels a little afraid of {problem_en}.", f"{name}坐在床边，房间一半亮一半暗，表情不安但不惊恐。"),
        ("try1", f"{name}把被子拉到头顶。", f"{name_en} pulls the blanket over their head.", f"{name}缩在被子里，只露出眼睛，床边有一双小拖鞋。"),
        ("feel", f"可是，{problem}好像变得更大了。", f"But {problem_en} seems to grow bigger.", f"房间阴影变长，{name}抱紧玩偶，画面仍然温柔、安全。"),
        ("helper", f"{companion}带着一盏小灯来了。", f"{companion_en} arrives with a tiny light.", f"{companion}从门口探进来，手里提着一盏暖黄色小灯。"),
        ("tool", f"他们把{magic}一颗一颗贴在墙上。", f"They place the {magic_en} on the wall, one by one.", f"{name}和{companion}一起贴{magic}，墙面出现一小片星光。"),
        ("breathe", f"{name}慢慢吸气，数到三。", f"{name_en} takes a slow breath and counts to three.", f"{name}闭眼深呼吸，{companion}在旁边轻轻点头。"),
        ("glow", f"房间亮起来了，{problem}变小了。", f"The room begins to glow, and {problem_en} feels smaller.", f"暖光充满房间，{name}睁开眼睛，表情放松。"),
        ("voice", f"{name}小声说：“我有点害怕。”", f"{name_en} whispers, “I am a little scared.”", f"{name}看着{companion}说出感受，画面安静、被接住。"),
        ("goodnight", f"晚安，勇敢的{name}。星星就在身边。", f"Goodnight, brave {name_en}. The stars are close.", f"结尾：{name}睡着，{magic}在墙上发光，{companion}守在床边。"),
    ]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--child-name", required=True)
    p.add_argument("--name-en", help="孩子昵称的英文写法，例如 Duoduo；英文页使用")
    p.add_argument("--age", type=int, choices=sorted(AGE_WORDS), default=4)
    p.add_argument("--setting", required=True)
    p.add_argument("--setting-en", default="a cozy little home")
    p.add_argument("--problem", required=True, help="孩子害怕/困惑的具体事物，如：黑、打雷、第一天上幼儿园")
    p.add_argument("--problem-en", default="the dark")
    p.add_argument("--companion", required=True)
    p.add_argument("--companion-en", default="a little friend")
    p.add_argument("--magic", required=True)
    p.add_argument("--magic-en", default="little star stickers")
    p.add_argument("--moral", required=True)
    p.add_argument("--style", choices=list(STYLES), default="watercolor")
    p.add_argument("--character-ref", type=Path, required=True, help="封面/角色参考图，用于锁主角")
    p.add_argument("--reference-paid-count", type=int, default=1)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("输出目录已存在；请新建目录以保留任务历史。")
    if not re.fullmatch(r"[\u4e00-\u9fa5A-Za-z]{1,8}", a.child_name):
        p.error("--child-name 只填孩子的名字/昵称，不要填学校、住址等个人信息。")
    if len(a.problem) > 10 or len(a.magic) > 12 or len(a.companion) > 12:
        p.error("问题/道具/伙伴名称请保持简短（≤12 字）。")
    for term in BANNED:
        if term in "".join([a.child_name, a.setting, a.problem, a.companion, a.magic, a.moral]):
            p.error("检测到儿童不适或广告法风险词：" + term)
    ref = a.character_ref.expanduser().resolve()
    if not ref.is_file() or ref.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        p.error("角色参考图必须是存在的 PNG/JPEG。")
    if a.reference_paid_count + 2 > 3:
        p.error("封面参考图 + 2 张样页会超过 3 张付费图上限。")

    name_en = a.name_en or (a.child_name if re.fullmatch(r"[A-Za-z ]{1,20}", a.child_name) else "the child")
    text_limit = AGE_WORDS[a.age]
    style_prompt = STYLES[a.style]
    all_pages = []
    for index, (beat, zh, en, visual) in enumerate(
        pages(a.child_name, name_en, a.setting, a.setting_en, a.problem, a.problem_en,
              a.companion, a.companion_en, a.magic, a.magic_en), 1
    ):
        if len(zh) > text_limit:
            raise ValueError(f"第 {index} 页中文 {len(zh)} 字，超过 {a.age} 岁页面上限 {text_limit} 字。")
        all_pages.append({
            "page": index,
            "beat": beat,
            "zh": zh,
            "en": en,
            "visual": visual,
        })
    selected = {4, 10}
    jobs = []
    for page in all_pages:
        if page["page"] not in selected:
            continue
        prompt = (
            f"Create one square picture-book illustration, page {page['page']} of 12. "
            f"Style: {style_prompt}. {page['visual']} "
            f"Character lock: {a.child_name}, a {a.age}-year-old child, warm brown eyes, soft round face, "
            "must match the supplied reference exactly in face, hair, skin tone and outfit. "
            f"Companion: {a.companion}. Setting: {a.setting}. "
            "Child-safe, gentle, no scary monster, no blood, no weapons, no text, no letters, no logo, no watermark. "
            "Leave the lower 18% calm and uncluttered for bilingual typesetting. "
            "One clear story moment, soft eye-level camera, warm and reassuring."
        )
        jobs.append({
            "id": f"page-{page['page']:02d}",
            "page": page["page"],
            "beat": page["beat"],
            "label": page["beat"],
            "prompt": prompt,
            "output": f"page-{page['page']:02d}.png",
            "state": "planned",
            "visual_review": None,
        })
    a.out.mkdir(parents=True)
    plan = {
        "schema_version": 1,
        "title_zh": f"{a.child_name} 与{a.magic}",
        "title_en": f"{name_en} and the {a.magic_en}",
        "child_name": a.child_name,
        "child_name_en": name_en,
        "age": a.age,
        "setting": a.setting,
        "setting_en": a.setting_en,
        "problem": a.problem,
        "problem_en": a.problem_en,
        "companion": a.companion,
        "companion_en": a.companion_en,
        "magic": a.magic,
        "magic_en": a.magic_en,
        "moral": a.moral,
        "style": a.style,
        "style_label": STYLES[a.style],
        "ratio": "1:1",
        "page_count": 12,
        "text_limit": text_limit,
        "pages": all_pages,
        "reference_images": [{"role": "character-lock", "path": str(ref), "sha256": digest(ref)}],
        "reference_paid_count": a.reference_paid_count,
        "paid_image_cap": 3,
        "jobs": jobs,
    }
    save(a.out / "plan.json", plan)
    md = [f"# {plan['title_zh']} / {plan['title_en']}", "", f"- 适龄：{a.age} 岁", f"- 主题：{a.problem}", f"- 品德：{a.moral}", ""]
    md += ["| 页 | 中文 | English |", "|---|---|---|"]
    md += [f"| {p['page']:02d} | {p['zh']} | {p['en']} |" for p in all_pages]
    md += ["", "## 插画样页", "", "- `page-04` → `page-04.png`（问题出现）", "- `page-10` → `page-10.png`（暖光解决）"]
    (a.out / "book.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (a.out / "prompts.md").write_text(
        "\n\n".join(f"## {job['id']}\n\n{job['prompt']}" for job in jobs) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "plan": str((a.out / "plan.json").resolve()),
        "pages": 12,
        "illustrations": len(jobs),
        "paid_total_with_reference": a.reference_paid_count + len(jobs),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
