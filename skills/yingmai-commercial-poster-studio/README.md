# 商业活动/门店促销/大促海报设计工坊

一句话活动信息，生成三版真正不同的商业海报：节日大促、新品发布、门店促销。真实底图、完整信息层级、精确像素、可编辑 HTML/SVG。

![实测商业海报三版](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-commercial-poster-studio-showcase.png)

## 能做什么

- “12.12 南京新街口店咖啡买一送一，做节日、发布、门店三版海报。”
- “周六商场中庭亲子课招生，原价 199，体验价 39，要有时间和地点。”
- “用这张新品图锁产品，做黑绿发布、红金大促、奶油门店三版。”

## 七步闭环

1. 校验活动名、时间、地点、优惠/条件、CTA、小字。
2. 从六种风格中选三种商业语气。
3. `plan_poster_set.py` 生成三版文案与底图任务。
4. `poster_gateway.py` 估价、`--ref` 锁产品、幂等恢复。
5. 外部渠道 `export` → 参考图工具 → `import`。
6. `render_posters.py` HTML 排字 + 精确像素 PNG + 对比板。
7. 审计信息层级/广告法，逐张看图复核。

## 目录结构

```text
commercial-poster-studio/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_poster_set.py   # 三版文案 + 底图任务
│   ├── poster_gateway.py    # 锁产品生成、估价、恢复
│   ├── audit_posters.py     # 信息层级/广告法/像素/回执
│   └── render_posters.py    # HTML 排版 + 精确 PNG + 对比板
├── templates/
│   ├── poster.html          # 单张海报版式
│   └── poster-board.html    # 1800×1400 对比板
└── references/
    ├── poster-hierarchy.md
    ├── provider-routing.md
    ├── ad-law-checklist.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- 3 张真实底图。
- 3 张 1080×1440（或 1080×1920）海报 PNG。
- 3 份单张 HTML、`poster-board.svg`、`poster-board.png`。
- `copy.json`、`poster-copy.md`、`audit-report.json`、`provenance.jsonl`。

## 快速开始

```bash
python3 scripts/plan_poster_set.py \
  --event '新街口咖啡买一送一' --date '12.12–12.15' \
  --venue '南京新街口店' --offer '同款咖啡买一送一，每人每日限 1 次' \
  --cta '到店出示活动页' --fineprint '数量有限，售完即止；活动详情以门店公示为准。' \
  --styles festival launch store --size 1080x1440 --out /tmp/poster-run

python3 scripts/poster_gateway.py estimate --plan /tmp/poster-run/plan.json
python3 scripts/poster_gateway.py generate --plan /tmp/poster-run/plan.json
python3 scripts/render_posters.py --plan /tmp/poster-run/plan.json --out /tmp/poster-out --png
python3 scripts/audit_posters.py --plan /tmp/poster-run/plan.json --allow-unreviewed
```

## 边界

- 不承诺销量、到店率或平台过审。
- 原价/现价必须可核对；不使用绝对化词、虚假比价或“最终解释权”。
- 1K 底图适合屏幕；A3/易拉宝印刷需更高分辨率重生成或专业放大。
- 产品/人物/字体素材需授权。

## 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。**

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

影脉科技（Harvey AI 工程与效率工坊）支持工作流定制、Skill 定制与 Agent 设计开发。
