# 儿童双语绘本与睡前故事插画一键出版工坊

说出孩子昵称、年龄、一个具体的小害怕和一个安慰物，生成 12 页中英双语绘本：角色一致的封面与样页、亲子共读文本、可打印方册 PDF。

![实测双语绘本展示板](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-kids-picture-book-showcase.png)

## 能做什么

- “给 4 岁的朵朵做 12 页双语绘本，她怕黑，用小狐狸和星星贴纸帮她入睡。”
- “儿子第一天上幼儿园有点紧张，做一本中英睡前故事，主角叫乐乐。”
- “用这张孩子插画做主角参考，做一本害怕打雷的水彩绘本，打印 A4 方册。”

## 七步闭环

1. 适龄与情绪安全审查（3–6 岁、无怪物/血腥/惩罚）。
2. 生成封面，作为角色 `--ref`。
3. `plan_picture_book.py` 输出 12 页中英文本 + 2 张样页任务。
4. `picture_book_gateway.py` 估价、锁角色生成、幂等恢复。
5. 外部渠道 `export` → 参考图工具 → `import`。
6. `render_picture_book.py` 输出 12 页 HTML、210mm PDF、1800×1400 展示板。
7. 审计 + 逐图复核角色/节拍/色调/安全。

## 目录结构

```text
kids-picture-book/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_picture_book.py      # 12 页双语文本 + 2 样页任务
│   ├── picture_book_gateway.py   # 封面、锁角色、估价、恢复
│   ├── audit_picture_book.py     # 页数/语言/适龄/尺寸/复核
│   └── render_picture_book.py    # 12 页 HTML/PDF + 展示板
├── templates/
│   └── picture-book.html         # 1800×1400 绘本展示板
└── references/
    ├── child-book-rulebook.md
    ├── provider-routing.md
    ├── print-delivery-spec.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- `book.md`：12 页中英双语文本。
- 1 张封面 + 2 张角色一致样页（共 3 张付费图）。
- `book.html`、`picture-book.pdf`（210×210mm，12 页）。
- `picture-book.html`、`picture-book.svg`、`picture-book.png`（1800×1400）。
- `audit-report.json` 与 `provenance.jsonl`。

## 快速开始

```bash
python3 scripts/picture_book_gateway.py still \
  --prompt 'Square children picture-book cover, a 4-year-old girl with warm brown eyes, yellow raincoat, jar of star stickers, a small orange fox, cozy room at night, soft watercolor, warm lamp, no text' \
  --ratio 1:1 --out /tmp/book-run/cover.png

python3 scripts/plan_picture_book.py \
  --child-name 朵朵 --name-en Duoduo --age 4 \
  --setting '森林小屋' --setting-en 'a little forest cottage' \
  --problem '黑' --problem-en 'the dark' \
  --companion '小狐狸阿橙' --companion-en 'a little orange fox' \
  --magic '星星贴纸' --magic-en 'star stickers' \
  --moral '把害怕说出来，黑暗就没那么可怕。' \
  --style watercolor --character-ref /tmp/book-run/cover.png \
  --reference-paid-count 1 --out /tmp/book-run

python3 scripts/picture_book_gateway.py estimate --plan /tmp/book-run/plan.json
python3 scripts/picture_book_gateway.py generate --plan /tmp/book-run/plan.json
python3 scripts/render_picture_book.py --plan /tmp/book-run/plan.json --out /tmp/book-out --png --pdf
python3 scripts/audit_picture_book.py --plan /tmp/book-run/plan.json --allow-unreviewed
```

## 边界

- 封面 + 2 张样页共 3 张付费图；其余 9 页是排版文本页，不冒充全部插画。
- 不收集儿童全名、学校、住址、生日、正脸照片。
- 不承诺印刷零色差；正式印刷前需打样。
- 不做医疗/心理诊断或教育成效承诺。

## 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。**

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

影脉科技（Harvey AI 工程与效率工坊）支持工作流定制、Skill 定制与 Agent 设计开发。
