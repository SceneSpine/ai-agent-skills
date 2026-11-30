# 微信表情包与个人 IP 萌宠 16 宫格全自动生成工坊

丢一张有授权的宠物、人像或 IP 图，做出一套真正能在聊天里用的 16 枚微信表情：角色一致、文案短、240×240 单格、可编辑展示板。

![实测 16 宫格表情包](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-wechat-sticker-pack-showcase.png)

## 能做什么

- “用我家柯基这张照片做一套 16 枚微信表情，可爱但不幼稚，文案短一点。”
- “这是我的个人 IP，做一套上班族日常表情，包含收到、加班、无语、庆祝。”
- “把猫咪图做成手绘风 16 宫格，输出 240×240 单格和展示板。”

## 七步闭环

1. 判断主体轮廓、识别点与授权。
2. 生成/确认角色参考图，锁脸、体型、配色。
3. `plan_sticker_pack.py` 固定 16 个高频文案与两个任务。
4. `sticker_gateway.py` 估价、`--ref` 生成 4×4 格图 + 主视觉。
5. 外部渠道 `export` → 参考图工具 → `import` 真图。
6. `render_sticker_pack.py` 用 ffmpeg 裁 16 张 240×240，跑审计并逐图复核。
7. 交付单格、格图、主视觉、HTML/SVG/PNG 与费用记录。

## 目录结构

```text
wechat-sticker-pack/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_sticker_pack.py     # 16 文案 + 格图/主视觉任务
│   ├── sticker_gateway.py       # 角色锁、生成、估价、恢复
│   ├── audit_sticker_pack.py    # 16 格/240px/回执/看图复核
│   └── render_sticker_pack.py   # 裁格 + HTML/SVG/Chrome PNG
├── templates/
│   └── sticker-pack.html        # 1800×1400 表情包展示板
└── references/
    ├── sticker-market-rules.md
    ├── provider-routing.md
    ├── wechat-platform-spec.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- 1 张真实 4×4 格图、1 张主视觉。
- 16 张 240×240 PNG 单格（ffmpeg 裁切 + 可选白底去除）。
- `sticker-pack.html`、`sticker-pack.svg`、`sticker-pack.png`。
- `pack-plan.md`、`provenance.jsonl`、`audit-report.json`。

## 快速开始

```bash
python3 scripts/sticker_gateway.py still \
  --prompt 'Character reference of a round-faced corgi mascot, short legs, cream and caramel fur, hand-painted 2D sticker style, thick outline, pure white background, no text' \
  --ratio 1:1 --out /tmp/sticker-run/character-ref.png

python3 scripts/plan_sticker_pack.py \
  --pack-name '柯基打工日记' \
  --subject '圆脸柯基，短腿，蜜桃臀，奶油与焦糖色毛发，手绘 2D 贴纸' \
  --subject-ref /tmp/sticker-run/character-ref.png \
  --style handpainted --out /tmp/sticker-run

python3 scripts/sticker_gateway.py estimate --plan /tmp/sticker-run/plan.json
python3 scripts/sticker_gateway.py generate --plan /tmp/sticker-run/plan.json
python3 scripts/render_sticker_pack.py --plan /tmp/sticker-run/plan.json --out /tmp/sticker-pack --png
python3 scripts/audit_sticker_pack.py --plan /tmp/sticker-run/plan.json --allow-unreviewed
```

## 边界

- 每套最多 3 张付费图（参考图 + 格图 + 主视觉），不为变体额外生成。
- 微信表情平台有独立审核，脚本只保证本地尺寸与文件规格。
- 宠物/人像/IP 需有授权；不使用明星脸、影视动漫 IP。
- 去底效果需实际检查；失败时保留白底并说明，不谎称透明。

## 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。**

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

影脉科技（Harvey AI 工程与效率工坊）支持工作流定制、Skill 定制与 Agent 设计开发。
