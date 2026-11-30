# 短视频/短剧分镜与 SceneSpine 一键出片导演工坊

把一句卖点、故事或一张产品图，变成可拍、可生成、可复核的短视频导演方案：黄金 3 秒钩子、逐秒分镜、参考图锁定关键帧、可编辑导演板。

![实测导演板](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-short-video-director-showcase.png)

## 一句话能做什么

- “把便携咖啡机的三个卖点做成 15 秒抖音竖屏分镜，第一帧抓人，出三张关键帧。”
- “这段职场逆袭故事拆成 60 秒短剧，标清时间、景别、字幕和反转点。”
- “用这张产品图锁外观，做视频号 30 秒种草 + B 站 16:9 分镜。”

不需要填 CSV/JSON，不需要手写英文提示词。Agent 读图、提炼主体，脚本负责节拍、费用门禁、任务恢复与审计。

## 七步闭环

1. 判断 15/30/60 秒节拍与平台安全区。
2. `plan_short_video.py` 生成脚本、三个钩子与关键帧任务。
3. 检查 SceneSpine 余额、模型与每张 3 积分的估价。
4. 用 `--ref` 锁主体生成关键帧，幂等提交、断点恢复。
5. 外部渠道 `export` → Agent 参考图工具 → `import` 真图。
6. 技术审计 + 逐帧看图复核（钩子/主体/构图/连续性）。
7. 输出 HTML、分层 SVG、1800×1400 PNG，并交接视频任务。

## 目录结构

```text
short-video-director/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_short_video.py       # 一句话 → 逐秒脚本 + 关键帧任务
│   ├── short_video_gateway.py    # SceneSpine 生图/视频、估价、断点恢复
│   ├── audit_short_video.py      # 尺寸/时长/文案/回执/看图复核
│   └── render_storyboard.py      # HTML + 分层 SVG + Chrome PNG
├── templates/
│   └── storyboard.html           # 1800×1400 导演板
└── references/
    ├── short-video-grammar.md
    ├── provider-routing.md
    ├── platform-delivery-checklist.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- `script.md`：逐秒分镜、景别、导演动作、字幕、口播、音效。
- 3 个不同心理角度的钩子备选。
- 3–4 张真实关键帧，含模型、积分、任务 ID、SHA-256 溯源。
- `storyboard.html`、`storyboard.svg`、可选 `storyboard.png`。
- `audit-report.json`：技术门禁与逐帧复核记录。

## 快速开始

```bash
python3 scripts/plan_short_video.py \
  --brief '便携咖啡机单手出浓缩，30 秒完成，清洗只要冲一下' \
  --topic '办公室手冲替代' --audience '早八打工人' \
  --offer '评论区回复「咖啡」领取选购清单' --save '每天省 12 分钟' \
  --platform douyin --duration 15 --style cinematic \
  --product /path/to/product.png --out /tmp/sv-run

python3 scripts/short_video_gateway.py estimate --plan /tmp/sv-run/plan.json
python3 scripts/short_video_gateway.py generate --plan /tmp/sv-run/plan.json
python3 scripts/audit_short_video.py --plan /tmp/sv-run/plan.json --allow-unreviewed
python3 scripts/render_storyboard.py --plan /tmp/sv-run/plan.json --out /tmp/sv-board --png
```

## 边界

- 不做播放量、涨粉、转化率或平台过审承诺。
- 不把待复核预览称为成片；没有视频 `task_id` 不声称已出片。
- 商品/人物参考图必须有使用权；无法确认时改用虚构主体。
- 生图/生视频按平台实际用量计费，买断费不包含模型费用。

## 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。**

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

影脉科技（Harvey AI 工程与效率工坊）支持工作流定制、Skill 定制与 Agent 设计开发。
