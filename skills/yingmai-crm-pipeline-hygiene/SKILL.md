---
name: "yingmai-crm-pipeline-hygiene"
display_name: "CRM 商机漏斗清理"
display_name_en: "CRM Pipeline Hygiene"
description: "核查活跃商机的阶段停留、下一步和预计成交日期，并找出疑似重复记录。 Audit open CRM opportunities for stagnant stages, missing next steps, stale close dates, and possible duplicates."
description_zh: "核查活跃商机的阶段停留、下一步和预计成交日期，并找出疑似重复记录。"
description_en: "Audit open CRM opportunities for stagnant stages, missing next steps, stale close dates, and possible duplicates."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验CRM 商机漏斗清理并解读每条异常证据。"
  - "按字段约定整理我的 deals 导出数据，生成CRM 商机漏斗清理报告。"
  - "复核CRM 商机漏斗清理报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled CRM Pipeline Hygiene sample and explain the evidence for each exception."
  - "Map my deals exports to the input contract and build a CRM Pipeline Hygiene report."
  - "Review the flagged rows in my CRM Pipeline Hygiene report, trace them to the input, and list follow-up checks."
---
# CRM 商机漏斗清理

核查活跃商机的阶段停留、下一步和预计成交日期，并找出疑似重复记录。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `deals` 包含 `id`, `account`, `opportunity`, `stage`, `stage_since`, `close_date`, `owner`, `next_step`。

配置样例：`{"as_of": "2026-11-30", "stage_max_days": {"proposal": 14, "qualified": 21}}`。


## 办理流程

1. stage_since 必须是进入当前阶段的日期。用 stage_max_days 为活跃阶段提供阈值，won 和 lost 单独视为关闭。
2. 同一规范化账户与机会名称命中时提示复查。子公司、同名项目和分期采购可能是独立商机，保留原始 ID。
3. 最终交付保留原 CRM 编号和建议补充字段。修改、合并或删除 CRM 记录须由使用者决定。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"as_of": "2026-11-30", "stage_max_days": {"proposal": 14, "qualified": 21}}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table deals=deals.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
