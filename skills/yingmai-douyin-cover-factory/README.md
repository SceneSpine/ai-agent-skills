# 抖音/视频号/B站爆款高点击封面工坊

一个主题，三版真正不同的封面：悬念、数字、反常识。真实底图 + 平台精确像素 + HTML 零错字大字 + 可编辑 SVG。

![实测封面三版](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-douyin-cover-factory-showcase.png)

## 能做什么

- “租房避坑视频，做三版抖音 3:4 封面，要有悬念但别太标题党。”
- “职场沟通 3 个误区，做视频号封面，标题短一点，人物放右边。”
- “用这张人物照锁脸，做 B 站 16:9 三版：数字、反常识、纪实。”

## 七步闭环

1. 选平台、画幅与安全区。
2. `plan_cover_set.py` 生成三种心理钩子与三张底图任务。
3. `cover_gateway.py` 估价、锁主体生成、幂等恢复。
4. 外部渠道 `export` → 参考图工具 → `import`。
5. `render_covers.py` 用 HTML 排字，导出精确像素 PNG。
6. 审计尺寸/文案/安全区，逐张看图复核。
7. 交付三版封面、HTML/SVG 与 A/B 建议。

## 目录结构

```text
douyin-cover-factory/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_cover_set.py    # 三版钩子 + 底图任务
│   ├── cover_gateway.py     # 锁主体生成、估价、恢复
│   ├── audit_covers.py      # 尺寸/文案/安全区/回执
│   └── render_covers.py     # HTML 排版 + 精确 PNG + 对比板
├── templates/
│   ├── cover.html           # 单张封面版式
│   └── cover-board.html     # 1800×1400 对比板
└── references/
    ├── cover-ctr-rulebook.md
    ├── provider-routing.md
    ├── platform-specs.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- 3 张真实底图。
- 3 张精确像素封面 PNG（1080×1440 或 1920×1080）。
- `cover-01/02/03.html`、`cover-board.svg`、`cover-board.png`。
- `copy.json`、`cover-copy.md`、`audit-report.json`、`provenance.jsonl`。

## 快速开始

```bash
python3 scripts/plan_cover_set.py \
  --topic '租房避坑' --audience '第一次租房的人' --action '看房' --number 3 \
  --style contrast --platform douyin --out /tmp/cover-run

python3 scripts/cover_gateway.py estimate --plan /tmp/cover-run/plan.json
python3 scripts/cover_gateway.py generate --plan /tmp/cover-run/plan.json
python3 scripts/render_covers.py --plan /tmp/cover-run/plan.json --out /tmp/cover-out --png
python3 scripts/audit_covers.py --plan /tmp/cover-run/plan.json --allow-unreviewed
```

## 边界

- 不承诺播放量、CTR、涨粉或平台审核结果。
- 三版必须换心理机制，不是换颜色。
- 数字必须真实可证；不使用绝对化/标题党高风险词。
- 底图不含文字，文字由 HTML 排版，保证零错字与可编辑。

## 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。**

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

影脉科技（Harvey AI 工程与效率工坊）支持工作流定制、Skill 定制与 Agent 设计开发。
