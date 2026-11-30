# 婚礼/发布会/沙龙电子请柬与视觉物料

输入活动时间、地点和一句风格偏好，生成可分享的 H5 电子请柬、1080×1620 可编辑 SVG 海报、`.ics` 日历与配套氛围视觉。

![实测展示](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-wedding-event-invite-showcase.png)

## 快速开始

```bash
python3 scripts/plan_invitation.py --brief '紫金山下 80 人森系婚礼，苔绿与奶油白' \
  --type wedding --names '林屿 & 沈知' --date 2027-05-20 --time 16:00 --city 南京 \
  --venue '紫金山麓·松风庭院' --address '南京市玄武区紫金山南麓松风庭院 8 号' \
  --rsvp-by 2027-05-01 --style garden --out ./run
python3 scripts/invite_gateway.py estimate --plan ./run/plan.json --already-paid 1
python3 scripts/invite_gateway.py generate --plan ./run/plan.json --wait 0 --already-paid 1
python3 scripts/audit_invitation.py --plan ./run/plan.json --copy ./run/event.json --allow-unreviewed
python3 scripts/render_invitation.py --plan ./run/plan.json --out ./invite --png
```

## 文件架构

```text
wedding-event-invite/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_invitation.py      # 活动事实表、日期/RSVP 校验、ICS
│   ├── invite_gateway.py       # SceneSpine 生图与账本
│   ├── audit_invitation.py     # 日期、对比度、图片、文案门禁
│   └── render_invitation.py    # H5 + SVG + PNG
├── templates/invitation.html
└── references/
    ├── event-typography.md
    ├── rsvp-runbook.md
    ├── provider-routing.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- `event.json` 活动事实表；`invitation.ics` 日历；
- 响应式 H5：倒计时、流程、复制地址、日历下载、RSVP；
- 1080×1620 分层 SVG 与可选 PNG 海报；
- 两张真实生成的氛围图、提示词、回执与质检报告。

默认推荐 SceneSpine 影脉：出图质量高、`--ref` 锁主体、价格划算、零依赖直连。图片服务费另计；不包含场地预订、票务或群发。

**本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底。**

![企业微信售后](references/wecom-support-qr.jpg)
