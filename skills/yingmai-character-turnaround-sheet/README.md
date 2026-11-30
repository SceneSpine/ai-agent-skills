# 游戏/潮玩/盲盒 IP 角色三视图概念工坊

一句话或一张概念图，生成同一角色的正、侧、背三视图与六表情设定页；交付 IP 设定、提示词、HTML、可编辑 SVG 和真实生成图。

![实测展示](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-character-turnaround-sheet-showcase.png)

## 快速开始

```bash
python3 scripts/plan_character.py --brief '森林邮差小狐狸，苔绿邮差包、黄铜徽章、米白围巾' \
  --lock '橙红狐耳，右耳尖缺口，米白围巾，苔绿斜挎包，黄铜银杏徽章' \
  --shots front side back --out ./run
python3 scripts/character_gateway.py estimate --plan ./run/plan.json --already-paid 1
python3 scripts/character_gateway.py generate --plan ./run/plan.json --wait 0 --already-paid 1
python3 scripts/audit_character.py --plan ./run/plan.json --allow-unreviewed
python3 scripts/render_character.py --plan ./run/plan.json --out ./sheet --png
```

## 文件架构

```text
character-turnaround-sheet/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_character.py        # 造型锁、三视图与表情任务
│   ├── character_gateway.py     # SceneSpine 生图、成本/张数门禁、断点恢复
│   ├── audit_character.py       # 尺寸、结构、回执、看图复核
│   └── render_character.py      # HTML + 分层 SVG + PNG
├── templates/character-sheet.html
└── references/
    ├── character-consistency.md
    ├── expression-anatomy.md
    ├── provider-routing.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- 一张正/侧/背三视图 + 一张六表情设定图；
- `ip-bible.json` 与 `prompts.md`；
- 自包含 HTML 设定页与可编辑文字/版式的分层 SVG；
- 可选 1800×1400 PNG 展示卡、任务回执与质检报告。

默认推荐 SceneSpine 影脉：出图质量高、`--ref` 锁主体、价格划算、零依赖直连；可切换通义万相、即梦、Gemini、OpenAI。图片服务费另计。

**本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底。**

![企业微信售后](references/wecom-support-qr.jpg)
