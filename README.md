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
| **`yingmai-acceptance-trace-matrix`** | **需求验收追踪矩阵** | 对齐需求清单与验收记录，标出无用例、无凭证、失败和未运行的验收项。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-acceptance-trace-matrix/README.md) |
| **`yingmai-campaign-budget-pacing`** | **营销投放预算进度核查** | 对照活动周期、已过天数和实耗金额，计算计划进度差，并区分预算已超与花费过慢。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-campaign-budget-pacing/README.md) |
| **`yingmai-competitor-evidence-radar`** | **竞品功能证据雷达** | 按竞品和功能记录官网证据、验证日期与适用版本，标出过期、冲突和未验证的判断。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-competitor-evidence-radar/README.md) |
| **`yingmai-content-approval-check`** | **营销内容发布审批检查** | 核对营销素材的最终版本、审批记录和素材授权标识，列出缺批、旧批和确认失败。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-content-approval-check/README.md) |
| **`yingmai-crm-pipeline-hygiene`** | **CRM 商机漏斗清理** | 核查活跃商机的阶段停留、下一步和预计成交日期，并找出疑似重复记录。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-crm-pipeline-hygiene/README.md) |
| **`yingmai-csv-quality-auditor`** | **CSV 数据交付质检** | 按字段规则核查 CSV 或 JSON 数据，定位主键重复、必填缺失、类型错误和枚举异常。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-csv-quality-auditor/README.md) |
| **`yingmai-customer-feedback-triage`** | **客户反馈优先级归并** | 用明确的反馈主题映射汇总受影响账户、严重性和复核证据，产出可追溯的处理队列。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-customer-feedback-triage/README.md) |
| **`yingmai-document-evidence-map`** | **文档主张与证据对照** | 根据主张表与引用表，定位无引文、反证和来源重复，交付逐条可回查的证据对照表。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-document-evidence-map/README.md) |
| **`yingmai-ecom-visual-studio`** | **电商全链路高转化生图与套图工坊** | 专为电商商家与运营打造的工程级全链路生图 Skill：一张手机实拍图即可锁主体生成场景底图，自动套用淘宝/拼多多/抖音/亚马逊 5 大高转化版式模板直出高清 PNG 与 Figma/Canva 可编辑 SVG，内置广告法违禁词与尺寸质检门禁，默认支持 SceneSpine 影脉通道并可自由切换主流生图 API。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-ecom-visual-studio/README.md) |
| **`yingmai-incident-timeline-builder`** | **生产事故时间线与响应间隔** | 将事故事件统一为 UTC 顺序，核查时间与证据，计算侦测、确认和恢复的时间间隔。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-incident-timeline-builder/README.md) |
| **`yingmai-inventory-cover-planner`** | **SKU 库存覆盖与补货量** | 按 SKU 和库位计算现货可售天数、预计到货前的缺口，以及目标覆盖期的补货参考量。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-inventory-cover-planner/README.md) |
| **`yingmai-kpi-variance-bridge`** | **经营指标差异桥** | 比较同口径目标和实际值，计算可加总指标的差额、变化率和各维度对总差额的贡献。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-kpi-variance-bridge/README.md) |
| **`yingmai-meeting-action-ledger`** | **影脉会议行动项与证据台账** | 从会议纪要或行动项表整理负责人、截止日期和逐条证据，识别缺失、逾期和重复编号。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-meeting-action-ledger/README.md) |
| **`yingmai-order-settlement-recon`** | **影脉订单结算与分笔对账** | 对齐订单与渠道打款流水并汇总分笔，定位少打、超打、缺打款和孤立打款记录。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-order-settlement-recon/README.md) |
| **`yingmai-release-readiness-gate`** | **版本发布准备度门禁** | 逐项核对发布检查清单的证据、目标版本和有效时限，给出可复核的上线建议。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-release-readiness-gate/README.md) |
| **`yingmai-renewal-calendar-auditor`** | **合同续期与通知日历** | 根据已确认的到期日和通知条件倒推自然日截止日期，发现漏填通知规则、负责人缺失和临期。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-renewal-calendar-auditor/README.md) |
| **`yingmai-return-reason-analyzer`** | **电商退货原因与高发 SKU** | 按发货批次和 SKU 计算退货率，拆解主因、退货结构与样本不足，并核查输入口径。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-return-reason-analyzer/README.md) |
| **`yingmai-sop-handoff-auditor`** | **流程交接与 SOP 断点检查** | 检查流程步骤的前置依赖、交付物、角色、接收人和验收标准，发现循环与交接断点。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-sop-handoff-auditor/README.md) |
| **`yingmai-supplier-quote-compare`** | **采购报价到岸成本比对** | 按照同一采购单位与指定汇率归一化报价，同时核对最小订购量、交期和报价有效期。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-supplier-quote-compare/README.md) |
| **`yingmai-support-sla-watch`** | **客服首响 SLA 核查** | 按工单优先级核算首次人工响应耗时，识别已违约、将超时和仍在时限内的工单。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-support-sla-watch/README.md) |
| **`yingmai-weekly-project-brief`** | **项目周报与阻塞清单** | 对比两期项目快照，标出新增、完成、阻塞、延期和移出范围的任务，生成周报底稿。 | Claude Code / Cursor / Codex / Antigravity / WorkBuddy | [查看详情 →](skills/yingmai-weekly-project-brief/README.md) |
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
