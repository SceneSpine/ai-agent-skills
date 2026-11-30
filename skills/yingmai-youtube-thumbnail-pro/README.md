# YouTube/B站知识区高 CTR 封面实验室

输入视频标题、受众和真实承诺，生成 3 套 1280×720 封面：每套都有独立点击心理策略、移动端安全区排版、精准 PNG、可编辑 SVG 和 CTR 复盘表。

![实测展示](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-youtube-thumbnail-pro-showcase.png)

## 快速开始

```bash
python3 scripts/plan_thumbnail.py --title '我用 AI 把周报时间砍掉 80%' \
  --channel 'AI 效率知识区' --audience '25-35 岁职场人' \
  --promise '把 weekly report 从 3 小时压缩到 30 分钟内' --out ./run
python3 scripts/thumbnail_gateway.py estimate --plan ./run/plan.json --already-paid 1
python3 scripts/thumbnail_gateway.py generate --plan ./run/plan.json --wait 0 --already-paid 1
python3 scripts/render_thumbnail.py --plan ./run/plan.json --out ./thumbs --png
python3 scripts/audit_thumbnail.py --plan ./run/plan.json --allow-unreviewed
```

## 文件架构

```text
youtube-thumbnail-pro/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_thumbnail.py       # 3 条 CTR 路线 + 2 张无字底图
│   ├── thumbnail_gateway.py    # SceneSpine 生图与预算门禁
│   ├── audit_thumbnail.py      # 1280×720、安全区、文案与声明校验
│   └── render_thumbnail.py     # HTML + SVG + 精确 PNG
├── templates/thumbnail.html
└── references/
    ├── ctr-playbook.md
    ├── platform-specs.md
    ├── provider-routing.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- 3 张 1280×720 PNG + 3 个分层 SVG；
- 2 张无字生成底图及真实任务回执；
- 3 套点击策略与 CTR 评分卡；
- 响应式预览页与质检报告。

默认推荐 SceneSpine 影脉：出图质量高、`--ref` 锁主体、价格划算、零依赖直连。图片服务费另计；不承诺播放量。

**本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底。**

![企业微信售后](references/wecom-support-qr.jpg)
