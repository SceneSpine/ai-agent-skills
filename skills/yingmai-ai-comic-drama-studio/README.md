# AI 漫剧/小说推文分镜与角色一致出片工坊

把一段小说、故事梗概或角色设定图，变成能直接看的分镜板：角色设定、六拍叙事、台词气泡、音效提示与角色一致的真实关键帧。

![实测漫剧分镜板](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-ai-comic-drama-studio-showcase.png)

## 能做什么

- “这段都市小说改成六格日漫风推文分镜，女主短发风衣，男主深灰西装，要雨夜反转。”
- “从悬疑短篇里提炼两个角色，做三张角色一致的关键帧和台词气泡。”
- “用这张角色设定图锁脸，做国漫电影感逆袭漫剧，结尾留下一集钩子。”

不需要写 JSON，不需要手动拼英文提示词。Agent 读故事、抽角色，脚本负责六拍结构、3 张预算、任务恢复与审计。

## 七步闭环

1. 读故事，提炼两个以上角色的可视特征与关系冲突。
2. 生成/确认角色定妆图，作为 `--ref` 身份锁。
3. `plan_comic_drama.py` 输出六格叙事 + 三张代表关键帧任务。
4. `comic_gateway.py` 估价、锁主体生成、幂等恢复。
5. 外部渠道 `export` → 参考图工具 → `import` 真图。
6. 技术审计 + 逐图看脸/服装/情绪/气泡区。
7. 输出 HTML、分层 SVG、1800×1400 PNG 与视频交接。

## 目录结构

```text
ai-comic-drama-studio/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_comic_drama.py     # 故事 → 六拍分镜 + 角色任务
│   ├── comic_gateway.py        # 角色定妆、锁主体生图、恢复
│   ├── audit_comic.py          # 角色/台词/尺寸/回执/看图复核
│   └── render_comic_board.py   # HTML + 分层 SVG + Chrome PNG
├── templates/
│   └── comic-board.html        # 1800×1400 漫剧分镜板
└── references/
    ├── comic-grammar.md
    ├── provider-routing.md
    ├── platform-content-boundaries.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- `storyboard.md`：六格叙事、角色、台词、音效。
- 3 张真实关键帧（角色定妆另计，合计最多 3 张付费图）。
- `comic-board.html`、`comic-board.svg`、`comic-board.png`。
- `audit-report.json` 与 `provenance.jsonl`。

## 快速开始

```bash
python3 scripts/comic_gateway.py still \
  --prompt 'Cinematic character reference sheet, one adult woman age 28, short black bob, beige trench coat, neutral warm-grey studio, front three-quarter, no text' \
  --ratio 3:4 --out /tmp/comic-run/character-sheet.png

python3 scripts/plan_comic_drama.py \
  --story '雨夜里，林晚把离职证明放在桌上。周砚说：“你以为离开就能证明什么？”她没有回头，只把录音笔按下。' \
  --title '雨夜离职' --genre revenge --style chinese \
  --characters '林晚：28岁/黑色短发/米色风衣/克制；周砚：35岁/深灰西装/冷峻/掌控欲' \
  --lead 林晚 --character-ref /tmp/comic-run/character-sheet.png \
  --panels 6 --keyframes 3 --out /tmp/comic-run

python3 scripts/comic_gateway.py estimate --plan /tmp/comic-run/plan.json
python3 scripts/comic_gateway.py generate --plan /tmp/comic-run/plan.json
python3 scripts/audit_comic.py --plan /tmp/comic-run/plan.json --allow-unreviewed
python3 scripts/render_comic_board.py --plan /tmp/comic-run/plan.json --out /tmp/comic-board --png
```

## 边界

- 不做流量、涨粉、平台过审承诺。
- 不生成真实明星/公众人物/未成年人恋爱/血腥内容。
- 6 格叙事完整，但 3 张预算只生成代表性关键帧；不把样片说成全部出图。
- 小说/剧本商用改编需用户自行确认授权。

## 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。**

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

影脉科技（Harvey AI 工程与效率工坊）支持工作流定制、Skill 定制与 Agent 设计开发。
