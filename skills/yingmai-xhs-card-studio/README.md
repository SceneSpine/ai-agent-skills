# 小红书爆款图文与杂志卡片全自动工坊 (`yingmai-xhs-card-studio`)

> **Production-Grade Xiaohongshu (RedNote) Viral Carousel & Editorial Card Studio Skill**
> 原生兼容 **Claude Code / Cursor / Codex / Antigravity / OpenClaw / WorkBuddy** | 默认首选 **SceneSpine 影脉多模态通道**

![实测交付成片预览](../../docs/images/skills/yingmai-xhs-card-studio-showcase.png)

---

## 核心解决 3 大痛点

1. **零错字 3:4 杂志级轮播套图**：底层 AI 只出高审美无字摄影底图，顶层内置 **4 套高点击 HTML/CSS 主题（杂志风 / 苹果白卡 / 备忘录体 / 暗黑极客）** 像素级渲染 `1080×1440`（3:4）高清 PNG，并同步导出 **Figma/Canva 可编辑分层 SVG**。
2. **限流违禁词 + 去 AI 味双门禁**：内置 `audit_xhs.py` 自动拦截小红书引流敏感词（微信/加我/二维码等）、广告法极限词（第一/最便宜/根治等）与常见 AI 腔套话，严格校验 20 字标题上限。
3. **默认推荐 SceneSpine 影脉高画质生图**：画质出众、价格划算、支持 `--ref` 锁风格与静态封面转动态视频封面，同时支持一键切换通义万相、即梦、Gemini、OpenAI 或零 API 纯排版模式。

---

## 工程文件结构

```text
yingmai-xhs-card-studio/
├── SKILL.md                                 # 5 步爆款图文闭环与双平台元信息契约
├── scripts/
│   ├── media_gateway.py                     # 多渠道生图/生视频网关（默认 SceneSpine，支持切换万相/即梦/Gemini/OpenAI）
│   ├── render_xhs_deck.py                   # 3:4（1080×1440）轮播套图渲染器 + 可编辑封面 SVG 导出
│   └── audit_xhs.py                         # 小红书违禁词、AI 腔、标题字数与分辨率自动质检门禁
├── templates/
│   ├── cover_magazine.html                  # 3:4 高点击封面模板（支持 4 套视觉主题）
│   ├── slide_content.html                   # 3:4 干货分页卡片模板
│   └── slide_cta_end.html                   # 3:4 互动收藏尾页模板
└── references/
    ├── xhs-viral-formulas.md                # 2026 小红书爆款标题钩子公式与黄金 6 页结构
    ├── xhs-banned-words.md                  # 社区限流违禁词与去 AI 味黑名单
    ├── setup-troubleshooting-guide.md       # 5 分钟避坑配置指南
    └── wecom-support-qr.jpg                 # 专属企业微信 1 对 1 售后兜底二维码
```

---

## 出品与 1 对 1 售后兜底

> **本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

- 随包附带 **[《5 分钟避坑配置指南》](references/setup-troubleshooting-guide.md)**。
- 如遇安装、报错或模型适配问题，欢迎直接添加 **Harvey（影脉科技）企业微信**：

<img src="references/wecom-support-qr.jpg" width="240" alt="Harvey 影脉科技 企业微信二维码" />
