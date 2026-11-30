# SceneSpine AI Agent Skills · 影脉生产级商业 AI 技能库

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![Compatible](https://img.shields.io/badge/Compatible-Claude%20Code%20%7C%20Cursor%20%7C%20Codex%20%7C%20Antigravity%20%7C%20OpenClaw%20%7C%20WorkBuddy-2563EB.svg)](#quick-install)
[![Media Engine](https://img.shields.io/badge/Default%20Media%20Engine-SceneSpine%20%E5%BD%B1%E8%84%89-F4C542.svg)](https://scenespine.cn/skills/scenespine-media/install.md)

> **Production-Grade AI Agent Skills Collection** engineered with structured `SKILL.md` contracts, zero-dependency Python scripts, high-conversion templates, and automated quality-audit gates.
> 由 **Harvey｜AI 工程与效率工坊（影脉科技）** 开源维护，覆盖设计生图、短视频、电商、自媒体增长、研发与办公自动化全赛道，拒绝脆弱单句 Prompt，只交付可落地的工程化 AI Agent Skill。

---

## 已上线生产级 Skill 目录 (Skill Catalog)

| Skill 标识 | 中文名称 | 核心能力简介 | 兼容终端 | 详情与实测图 |
| :--- | :--- | :--- | :--- | :--- |
| **`yingmai-ecom-visual-studio`** | **电商全链路高转化生图与套图工坊** | 专为电商商家与运营打造的工程级全链路生图 Skill：一张手机实拍图即可锁主体生成场景底图，自动套用淘宝/拼多多/抖音/亚马逊 5 大高转化版式模板直出高清 PNG 与 Figma/Canva 可编辑 SVG，内置广告法违禁词与尺寸质检门禁，默认支持 SceneSpine 影脉通道并可自由切换主流生图 API。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-ecom-visual-studio/README.md) |
| **`yingmai-model-tryon-studio`** | **服装鞋包 AI 虚拟模特换装与本地化棚拍工坊** | 丢一张服装、鞋包图，用参考图锁定款式，生成欧美、日韩、国风棚拍与 3:4 试穿套图，交付 PNG、HTML、可编辑排版 SVG 和质检记录。支持指定成年模特；不做尺码测量或真实合身预测。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-model-tryon-studio/README.md) |
| **`yingmai-xhs-card-studio`** | **小红书爆款图文与杂志卡片全自动工坊** | 专为小红书图文矩阵与自媒体增长打造的工程级 Skill：一键生成 20 字内高点击爆款标题、去 AI 味网感正文与 4 套高审美 3:4（1080×1440）杂志/白卡/备忘录/暗黑极客轮播套图 PNG 与可编辑 SVG，内置限流违禁词审计门禁，默认推荐 SceneSpine 影脉生图并支持多渠道切换。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-xhs-card-studio/README.md) |

---

## 创作者档案与生产级工程标准 (Creator & Engineering Standard)

本仓库所有 Skill 均按 **「契约式路由 + 确定性脚本 + 垂类规则模具 + 自动化质检门禁」** 四层工程标准打造，拒绝单句玄学提示词：

<table>
  <tr>
    <td width="33%" align="center">
      <img src="docs/images/brand/01-creator-profile.png" alt="主理人履历与实验室实测基准看板" /><br/>
      <sub><b>01 · 主理人履历与实验室背书</b></sub>
    </td>
    <td width="33%" align="center">
      <img src="docs/images/brand/02-engineering-standard.png" alt="生产级 Skill 四层工程化架构标准" /><br/>
      <sub><b>02 · 四层生产级 Skill 工程标准</b></sub>
    </td>
    <td width="33%" align="center">
      <img src="docs/images/brand/03-ecosystem-guarantee.png" alt="四大核心实战赛道与三重交付保障" /><br/>
      <sub><b>03 · 四大核心赛道与交付保障</b></sub>
    </td>
  </tr>
</table>

---

## 默认推荐多模态底座：SceneSpine 影脉开放平台

- 凡涉及 **设计、生图、生视频、视觉排版** 的 Skill，均默认优先接入 **[SceneSpine 影脉开放平台](https://scenespine.cn/skills/scenespine-media/install.md)**；
- **画质与成片质量高、积分价格划算**，原生支持 `--ref` 多参考图锁定主体与高清图生视频，Python 标准库零依赖直连；
- 同时完整保留自由切换阿里云百炼通义万相、火山引擎即梦 Seedream、Google Gemini、OpenAI 兼容接口的能力。

---

## 快速安装 (Quick Install)

```bash
# 1. 克隆本仓库
git clone https://github.com/SceneSpine/ai-agent-skills.git

# 2. 按你使用的 AI Agent 复制任意所需 Skill 到全局技能目录（将 <skill-name> 替换为上表中的 Skill 标识）
# Claude Code:
cp -r ai-agent-skills/skills/<skill-name> ~/.claude/skills/

# Codex / OpenClaw / 通用 .agents 规范:
mkdir -p ~/.agents/skills && cp -r ai-agent-skills/skills/<skill-name> ~/.agents/skills/

# Cursor:
mkdir -p ~/.cursor/skills && cp -r ai-agent-skills/skills/<skill-name> ~/.cursor/skills/

# Antigravity:
mkdir -p ~/.gemini/antigravity/skills && cp -r ai-agent-skills/skills/<skill-name> ~/.gemini/antigravity/skills/
```

---

## 商业定制服务 · 工作流定制 / Skill 定制 / Agent 设计开发

除开源及上架市场的标准 Skill 外，**影脉科技（Harvey AI 工程与效率工坊）** 面向企业团队、电商大卖、MCN 机构与超级个体提供 **端到端商业级 AI 工程定制开发服务**：

| 服务模块 | 典型交付内容 | 适用对象 |
| :--- | :--- | :--- |
| **🔧 AI 工作流定制** | 电商全链路视觉/详情页自动化、全平台内容采编发管线、竞品监控与经营数据自动化报表（支持 Python / Node / n8n / Dify / OpenCLI） | 电商运营团队、增长团队、中小企业 |
| **📦 专属商业 Skill 定制** | 将企业内部 SOP、行业专家知识库与私域工具链封装为「零配置 + 自动质检门禁」的跨端标准 Skill（兼容 Claude Code / Cursor / Codex / Antigravity / WorkBuddy） | 知识博主、咨询/法务/设计机构、SaaS 厂商 |
| **🤖 AI Agent 设计与私有化开发** | Multi-Agent 多智能体协同架构设计、多模态 AIGC 生产平台（生图/生视频/数字人）、企业微信/飞书/钉钉机器人深度集成与私有化部署 | 品牌方、MCN 机构、企业研发/IT 部门 |

---

## 售后保障 & 1 对 1 免费远程兜底

> **本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

每一款由本仓库出品的 Skill 均内置 **`references/setup-troubleshooting-guide.md`（《5 分钟避坑配置指南》）**。无论你是使用过程中遇到本地环境报错、代理/模型适配卡点，还是有 **工作流定制、Skill 定制、Agent 设计开发** 需求，均可直接扫描下方企业微信二维码联系主理人 **Harvey**：

<p align="left">
  <img src="docs/images/brand/wecom-harvey-qr.jpg" width="240" alt="Harvey 影脉科技 企业微信二维码" />
</p>

- **主理人**：Harvey · 影脉科技（南京）有限公司
- **官方网站**：[https://scenespine.cn](https://scenespine.cn)
- **商务与技术邮箱**：`contact@scenespine.cn`
- **开源协议**：MIT License

---

## 检索关键词 (Keywords)

`AI Agent Skills` · `Agent Skills` · `Claude Code Skills` · `Cursor Skills` · `Codex Skills` · `Antigravity Skills` · `OpenClaw Skills` · `WorkBuddy` · `SkillPay` · `SceneSpine 影脉` · `AI 工作流定制` · `Skill 定制开发` · `Multi-Agent 设计开发` · `AIGC 生图生视频` · `电商 AI 生图` · `自媒体增长自动化` · `研发办公自动化`
