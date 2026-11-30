# 复杂干货一图看懂信息长图工坊

把有来源的干货整理成 5 段式中文信息长图：1200px 真实 PNG、可编辑 SVG、来源台账、两张无字编辑插画。每个数字都能回到你提供的来源。

![实测展示](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-infographic-card-engine-showcase.png)

## 快速开始

```bash
python3 scripts/plan_infographic.py --brief '下午三点为什么崩溃' --audience '25-40 岁上班族' \
  --facts '成年人通常需要 7 小时以上睡眠|AASM/SRS 2015 共识|7h+;健康成年人每日 400mg 咖啡因通常不产生危险副作用|FDA|400mg' \
  --source-url 'https://www.cdc.gov/sleep/about_sleep/how_much_sleep.html' --out ./run
python3 scripts/infographic_gateway.py estimate --plan ./run/plan.json --already-paid 1
python3 scripts/infographic_gateway.py generate --plan ./run/plan.json --wait 0 --already-paid 1
python3 scripts/render_infographic.py --plan ./run/plan.json --out ./long --png
python3 scripts/audit_infographic.py --plan ./run/plan.json --html ./long/infographic.html --png ./long/infographic.png
```

## 文件架构

```text
infographic-card-engine/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_infographic.py     # 事实台账、5 段层级、自动高度
│   ├── infographic_gateway.py  # 两张编辑插画、预算门禁
│   ├── audit_infographic.py    # 数字溯源、来源、长图尺寸
│   └── render_infographic.py   # 长图 HTML + SVG + PNG
├── templates/infographic.html
└── references/
    ├── information-design.md
    ├── data-verification.md
    ├── provider-routing.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- 1200px 宽真实长图 PNG（高度由版式自动计算）；
- 可编辑文字/版式的 SVG 与自包含 HTML；
- `data-source.json` 事实台账与 `source-notes.md`；
- 2 张无字编辑插画、提示词、回执与质检报告。

默认推荐 SceneSpine 影脉：出图质量高、`--ref` 锁主体、价格划算、零依赖直连。插画只做隐喻；不做医疗诊断、投资建议或独立事实核查。

**本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底。**

![企业微信售后](references/wecom-support-qr.jpg)
