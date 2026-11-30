# 电商全链路高转化生图与套图工坊 (`yingmai-ecom-visual-studio`)

> **Production-Grade E-Commerce AI Product Photography, High-CTR Listing & Editable SVG Suite Skill**
> 原生兼容 **Claude Code / Cursor / Codex / Antigravity / WorkBuddy / OpenClaw** | 默认首选 **SceneSpine 影脉多模态通道**

![实测交付成片预览](../../docs/images/skills/yingmai-ecom-visual-studio-showcase.png)

---

## 为什么做这款 Skill？（解决电商 AI 生图 4 大核心痛点）

1. **彻底告别“AI 画中文错字/乱码”**：采用 **「底层 AI 锁主体无字场景生图 + 顶层 HTML/SVG 高转化版式精准排版」** 双层架构，中英文营销文案 100% 锐利清晰，改字改价秒出。
2. **商品主体保真锁定（Product Identity Lock）**：通过 `--ref` 传入手机实拍图或白底图，自动编译锁主体结构化提示词，锁定商品轮廓、材质、色彩与 Logo 丝印，避免货不对板。
3. **一次生成，Figma / Canva 二次可编辑**：除直出高清 PNG 套图外，同步导出包含独立背景层、标题层、卖点胶囊层的 **可编辑分层 `.svg`**，运营/美工拖进 Figma、Canva 或 MasterGo 即可双击改字。
4. **广告法违禁词与平台规范自动门禁**：出图前自动拦截「第一、最便宜、国家级、根治、100%有效」等广告法高风险违禁词，并校验多平台分辨率与尺寸规范。

---

## 核心能力与 14 个工程文件架构

```text
yingmai-ecom-visual-studio/
├── SKILL.md                                 # 6 步标准执行闭环与双平台元信息契约
├── scripts/
│   ├── image_gateway.py                     # 多渠道生图/生视频网关（默认首选 SceneSpine，支持切换通义万相/即梦/Gemini/OpenAI）
│   ├── prompt_compiler.py                   # 锁主体无字场景提示词编译器（支持 8 大类目布光配方）
│   ├── render_suite.py                      # 高转化 HTML 模板渲染引擎（同步导出高清 PNG + 可编辑分层 SVG）
│   └── audit_listing.py                     # 广告法违禁词拦截 + 平台尺寸与体积自动质检门禁
├── templates/
│   ├── main_hero_tmall.html                 # 天猫 / 京东 1:1 极简大牌质感主图 (1200×1200)
│   ├── main_ctr_pdd.html                    # 拼多多 / 淘系 1:1 高点击利益点卖点图 (1200×1200)
│   ├── cover_seed_douyin.html               # 抖音电商 / 小红书 3:4 氛围种草首图 (1080×1440，含 UI 安全区)
│   ├── crossborder_aplus_amazon.html        # Amazon / TikTok Shop 跨境卖点信息卡 (1600×1600)
│   └── detail_5screen_long.html             # 黄金五屏高转化详情页长图模板
└── references/
    ├── platform-specs.md                    # 六大电商平台尺寸、白底与防降权硬规范
    ├── category-lighting-recipes.md         # 八大高频类目锁主体布光与场景配方库
    ├── ad-law-compliance.md                 # 广告法极限违禁词与平台合规字典
    └── provider-setup-guide.md              # SceneSpine 默认通道与多厂商 API 配置手册
```

---

## 推荐生图与视频引擎：SceneSpine 影脉开放平台

本 Skill 默认首选 **[SceneSpine 影脉开放平台](https://scenespine.cn/skills/scenespine-media/install.md)**：
- **画质高且支持锁主体**：原生支持 `--ref` 多参考图生图，电商产品轮廓、材质与色彩高度保真；
- **价格划算、透明估价**：生成前可实时查询模型价目与积分余额，综合成本远低于传统棚拍与同类商业 API；
- **图生带货短视频联动**：生成的静态场景主图可直接调用 `video --ref` 一键生成 5 秒 9:16 运镜带货短视频；
- **零依赖开箱即用**：纯 Python 3.9+ 标准库直连，同时支持一句话让 Agent 帮您切换到阿里云百炼通义万相、火山引擎即梦 Seedream、Google Gemini 或 OpenAI 兼容网关。

---

## 快速安装与使用 (Quick Start)

### 方式一：通过 GitHub 一键安装到 AI Agent
将本目录复制到对应 Agent 的全局技能目录即可生效：
- **Claude Code**：`~/.claude/skills/yingmai-ecom-visual-studio`
- **Codex / 通用 `.agents`**：`~/.agents/skills/yingmai-ecom-visual-studio`
- **Cursor**：`~/.cursor/skills/yingmai-ecom-visual-studio`
- **Antigravity**：`~/.gemini/antigravity/skills/yingmai-ecom-visual-studio`

### 方式二：在对话中直接唤起（示例指令）
- 「帮我给这款陶瓷保温杯生成淘宝大牌主图、拼多多高点击卖点图和抖音 3:4 种草封面，附带可编辑 SVG」
- 「我有一张实拍护肤品白底图 `./serum.png`，用 SceneSpine 锁主体生成极简洞石光影场景并合成五屏详情页」
- 「把电商生图默认渠道切换到阿里云百炼通义万相，并检查文案里有没有广告法违禁词」

---

## 出品与 1 对 1 售后兜底

> **本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

- 随包附带 **[《5 分钟避坑配置指南》](references/setup-troubleshooting-guide.md)**，覆盖 Python 环境、代理冲突、Playwright 渲染与多渠道密钥配置。
- 如遇任何安装、报错或模型适配卡点，欢迎直接添加 **Harvey（影脉科技）企业微信** 免费远程兜底：

<img src="references/wecom-support-qr.jpg" width="240" alt="Harvey 影脉科技 企业微信二维码" />

- **出品团队**：Harvey｜AI 工程与效率工坊 · 影脉科技（南京）有限公司
- **官方生态**：[SceneSpine 影脉多模态平台](https://scenespine.cn) ｜ 支付宝 SkillPay ｜ WorkBuddy 开放平台
