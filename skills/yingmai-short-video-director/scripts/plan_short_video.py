#!/usr/bin/env python3
"""Turn a one-line story or product brief into a timed short-video directing plan."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

PLATFORMS = {
    "douyin": ("抖音", "9:16", "1080x1920", "右侧 18% 与底部 22% 保留字幕/按钮安全区"),
    "shipinhao": ("视频号", "9:16", "1080x1920", "底部 24% 保留社交文案区，人物面部居中偏上"),
    "bilibili": ("B站", "16:9", "1920x1080", "右下角 12% 避开播放控件，标题区置左上"),
}

STYLES = {
    "cinematic": "电影感写实广告，低饱和暖灰，硬质侧逆光，浅景深，真实材质纹理",
    "documentary": "纪实手持质感，自然窗光，轻微颗粒，真实生活场景，不摆拍",
    "ugc": "手机原生竖屏质感，明亮自然光，近距离口播视角，生活化但不杂乱",
}

BEATS = {
    15: [
        ("hook", 0, 3, "冲突特写", "把最大反差放在第一帧", "先给结果，再解释"),
        ("pain", 3, 7, "问题近景", "让观众认出自己的麻烦", "痛点必须具体"),
        ("proof", 7, 12, "演示中景", "用一个可见动作证明", "不靠形容词"),
        ("cta", 12, 15, "结果定格", "给出下一步动作", "只留一个 CTA"),
    ],
    30: [
        ("hook", 0, 3, "冲突特写", "三秒内出现反常识画面", "首帧即封面"),
        ("context", 3, 8, "环境全景", "交代人物/产品与场景", "一句字幕说清是谁"),
        ("pain", 8, 13, "问题近景", "呈现具体损失或尴尬", "不要泛泛而谈"),
        ("proof", 13, 21, "操作中景", "展示过程与关键细节", "镜头跟随手部动作"),
        ("payoff", 21, 27, "结果特写", "结果对比，情绪释放", "前后对照"),
        ("cta", 27, 30, "定格", "一个明确动作", "口播与字幕同一句"),
    ],
    60: [
        ("hook", 0, 4, "冲突特写", "反常识第一帧", "先给结果"),
        ("context", 4, 10, "环境全景", "人物、地点、目标", "一句话建立身份"),
        ("trigger", 10, 17, "事件中景", "意外打破日常", "可见的动作触发"),
        ("struggle", 17, 27, "跟拍中景", "第一次尝试失败", "保留真实阻力"),
        ("turn", 27, 37, "关键特写", "发现方法/产品", "转折点必须可视化"),
        ("proof", 37, 49, "操作蒙太奇", "三步演示与细节", "每步只讲一个点"),
        ("payoff", 49, 56, "结果特写", "结果与情绪", "与开头形成回环"),
        ("cta", 56, 60, "定格", "下一步动作", "只留一个入口"),
    ],
}

HOOKS = [
    ("反常识", "别再{topic}了，先看这 3 秒"),
    ("结果前置", "把{topic}做对后，我只用了{save}"),
    ("身份代入", "{audience}最容易忽略的{topic}细节"),
]

BANNED = ("全网第一", "绝对", "100%有效", "永久", "包治", "零风险", "国家级", "顶级")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def clean(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brief", required=True, help="一句话故事、卖点或口播主题")
    p.add_argument("--topic", required=True, help="视频主题，用于钩子与字幕")
    p.add_argument("--audience", default="想提升效率的人")
    p.add_argument("--offer", default="在评论区回复关键词领取清单")
    p.add_argument("--save", default="一半时间", help="结果前置钩子里的量化收益，须真实可证")
    p.add_argument("--hook", help="可选：覆盖默认首句钩子，≤16 字")
    p.add_argument("--platform", choices=list(PLATFORMS), default="douyin")
    p.add_argument("--duration", type=int, choices=sorted(BEATS), default=15)
    p.add_argument("--style", choices=list(STYLES), default="cinematic")
    p.add_argument("--product", type=Path, help="可选商品/人物参考图，用于锁主体")
    p.add_argument("--keyframes", type=int, choices=(3, 4, 6), default=3)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("输出目录已存在；请换一个新目录，保留任务与回执历史。")
    if len(a.brief.strip()) < 6 or len(a.topic.strip()) < 2:
        p.error("Brief 至少 6 个字，topic 至少 2 个字。")
    if len(a.save) > 12:
        p.error("--save 请用短而可证的收益描述，不超过 12 个字。")
    refs = []
    if a.product:
        image = a.product.expanduser().resolve()
        if not image.is_file() or image.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            p.error("参考图必须是存在的 PNG/JPEG。")
        refs.append({"role": "product-or-subject", "path": str(image), "sha256": digest(image)})

    platform, ratio, pixels, safe = PLATFORMS[a.platform]
    beats = BEATS[a.duration]
    if beats[-1][2] != a.duration:
        p.error("内部时长表不完整。")
    for term in BANNED:
        if term in a.brief + a.topic + a.offer:
            p.error("检测到广告法高风险绝对化表述：" + term)

    hooks = [
        {"angle": name, "line": clean(line.format(topic=a.topic, audience=a.audience, save=a.save), 16)}
        for name, line in HOOKS
    ]
    if a.hook:
        if len(a.hook) > 16:
            p.error("--hook 不能超过 16 字。")
        hooks.insert(0, {"angle": "指定", "line": a.hook})
        chosen = a.hook
    else:
        chosen = hooks[0]["line"]
    script_rows = []
    for index, (beat, start, end, framing, direction, rule) in enumerate(beats, 1):
        spoken = {
            "hook": chosen,
            "context": f"这是关于{a.topic}的一天。",
            "pain": f"以前我也卡在同一个问题：{clean(a.brief, 18)}",
            "trigger": "直到一个很小的动作，让事情开始变了。",
            "struggle": "第一次并没有成功，问题反而更明显。",
            "turn": f"真正有用的，是把{a.topic}拆成可执行的三步。",
            "proof": "看这个细节：动作、反馈、结果，一次完成。",
            "payoff": f"结果就是：{a.save}，而且过程可复现。",
            "cta": a.offer,
        }[beat]
        script_rows.append({
            "beat": beat,
            "start": start,
            "end": end,
            "seconds": end - start,
            "framing": framing,
            "direction": direction,
            "rule": rule,
            "subtitle": clean(spoken, 22),
            "voiceover": clean(spoken, 42),
            "sfx": "低频冲击 + 环境声" if beat in ("hook", "turn") else "轻环境声",
        })

    key_specs = [
        ("hook", "首帧/封面关键帧", "冲突最强的一瞬间，主体占画面 55%，面部或产品正面清晰，右侧留标题空间"),
        ("proof", "证明关键帧", "手部或产品与结果同框，动作方向清晰，背景干净，能一眼看懂发生了什么"),
        ("cta", "收束关键帧", "结果定格，主体与一句动作提示同框，底部留字幕区，不出现第二个焦点"),
        ("context", "环境建立帧", "交代空间与身份，主体全身/半身，环境有信息但不抢主体"),
        ("turn", "转折帧", "光线或构图发生明显变化，主体姿态从被动转主动"),
        ("payoff", "结果帧", "结果与开头构图呼应，情绪释放，画面比首帧更明亮"),
    ]
    selected = key_specs[: a.keyframes]
    jobs = []
    for index, (beat, label, visual) in enumerate(selected, 1):
        lock = ("主体锁定（最高优先级）：严格保持参考图中的外形、颜色、材质、结构与标识，不改造商品。"
                if refs else "原创虚构主体；不得出现真实品牌标识、真实人物肖像或可识别的水印。")
        prompt = (
            f"Create one photorealistic vertical keyframe for a {a.duration}-second {platform} short video. "
            f"Frame {index} of {len(selected)}, beat: {beat}. {visual}. "
            f"Visual style: {STYLES[a.style]}. Aspect ratio {ratio}, composition for {pixels}. "
            f"{lock} Story context: {clean(a.brief, 80)}. "
            f"Leave intentional negative space for Chinese subtitles ({safe}). "
            "Natural skin and material texture, believable anatomy, one clear subject, no collage, "
            "no split screen, no extra limbs, no text, no logo, no watermark. Render the photograph only."
        )
        jobs.append({
            "id": f"kf{index}-{beat}",
            "beat": beat,
            "label": label,
            "prompt": prompt,
            "output": f"kf{index}-{beat}.png",
            "state": "planned",
            "visual_review": None,
        })
    a.out.mkdir(parents=True)
    plan = {
        "schema_version": 1,
        "brief": a.brief,
        "topic": a.topic,
        "audience": a.audience,
        "offer": a.offer,
        "platform": a.platform,
        "platform_label": platform,
        "ratio": ratio,
        "pixels": pixels,
        "safe_zone": safe,
        "duration": a.duration,
        "style": a.style,
        "hooks": hooks,
        "beats": script_rows,
        "reference_images": refs,
        "jobs": jobs,
    }
    save(a.out / "plan.json", plan)
    lines = [
        f"# {a.topic} · {a.duration}s {platform} 分镜脚本",
        "",
        f"- 受众：{a.audience}",
        f"- 画幅：{ratio} / {pixels}",
        f"- 安全区：{safe}",
        f"- 主钩子：{chosen}",
        "",
        "| # | 时间 | 节拍 | 景别 | 导演动作 | 字幕 |",
        "|---|---|---|---|---|---|",
    ]
    for i, row in enumerate(script_rows, 1):
        lines.append(f"| {i} | {row['start']}-{row['end']}s | {row['beat']} | {row['framing']} | {row['direction']} | {row['subtitle']} |")
    lines += ["", "## 三个钩子备选", ""]
    lines += [f"- {h['angle']}：{h['line']}" for h in hooks]
    lines += ["", "## 关键帧", ""]
    lines += [f"- `{j['id']}` → `{j['output']}`：{j['label']}" for j in jobs]
    (a.out / "script.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (a.out / "prompts.md").write_text(
        "\n\n".join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "plan": str((a.out / "plan.json").resolve()),
        "script": str((a.out / "script.md").resolve()),
        "jobs": len(jobs),
        "ratio": ratio,
        "duration": a.duration,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
