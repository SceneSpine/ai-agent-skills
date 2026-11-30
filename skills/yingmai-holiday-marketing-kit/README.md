# 全年节气与大促全套营销图包

输入品牌、主推节日与日期，生成三阶段营销节奏、全年节气/大促参考日历、3 种尺寸主视觉、方形社交图、可编辑 SVG 与日历卡。

![实测展示](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-holiday-marketing-kit-showcase.png)

## 快速开始

```bash
python3 scripts/plan_holiday.py --brand '山隐茶事' --campaign '春节' --date 2027-02-06 --year 2027 \
  --tone '东方新奢，克制留白，茶汤暖金' --product '新春茶礼盒' \
  --palette '#7A2E2A,#D8B36A,#F3EBDD' --secondary '中秋' --secondary-date 2027-09-15 --out ./run
python3 scripts/holiday_gateway.py estimate --plan ./run/plan.json --already-paid 1
python3 scripts/holiday_gateway.py generate --plan ./run/plan.json --wait 0 --already-paid 1
python3 scripts/render_holiday.py --plan ./run/plan.json --out ./pack --png
python3 scripts/audit_holiday.py --plan ./run/plan.json --out ./pack
```

## 文件架构

```text
holiday-marketing-kit/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_holiday.py         # 日历、阶段、尺寸矩阵、文案
│   ├── holiday_gateway.py      # 两张节日底图、预算门禁
│   ├── audit_holiday.py        # 像素、安全区、字数、日期顺序
│   └── render_holiday.py       # 3 尺寸 + 方形 + 日历卡 + 展示卡
├── templates/
│   ├── holiday.html
│   └── calendar.html
└── references/
    ├── festival-calendar.md
    ├── campaign-playbook.md
    ├── provider-routing.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- 1080×1440、1080×1920、1920×1080 三种主视觉 + 1080×1080 方形图；
- 24 节气 + 商业节点 + 主推活动的全年日历卡；
- 预热/爆发/返场三阶段文案表；
- 可编辑 SVG、HTML、1800×1400 展示卡与质检报告。

默认推荐 SceneSpine 影脉：出图质量高、`--ref` 锁主体、价格划算、零依赖直连。农历日期、价格机制与平台规则需发布前确认。

**本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底。**

![企业微信售后](references/wecom-support-qr.jpg)
