---
name: "yingmai-support-sla-watch"
display_name: "客服首响 SLA 核查"
display_name_en: "Support SLA Watch"
description: "按工单优先级核算首次人工响应耗时，识别已违约、将超时和仍在时限内的工单。 Calculate first human response times against service targets and flag overdue or near-breach support tickets."
description_zh: "按工单优先级核算首次人工响应耗时，识别已违约、将超时和仍在时限内的工单。"
description_en: "Calculate first human response times against service targets and flag overdue or near-breach support tickets."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验客服首响 SLA 核查并解读每条异常证据。"
  - "按字段约定整理我的 tickets 导出数据，生成客服首响 SLA 核查报告。"
  - "复核客服首响 SLA 核查报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Support SLA Watch sample and explain the evidence for each exception."
  - "Map my tickets exports to the input contract and build a Support SLA Watch report."
  - "Review the flagged rows in my Support SLA Watch report, trace them to the input, and list follow-up checks."
---
# 客服首响 SLA 核查

按工单优先级核算首次人工响应耗时，识别已违约、将超时和仍在时限内的工单。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `tickets` 包含 `id`, `priority`, `opened`, `first_human_reply`。

配置样例：`{"as_of": "2026-11-30T07:00:00Z", "minutes": {"P1": 30, "P2": 90}, "near_minutes": 10}`。


## 办理流程

1. 使用带时区的 ISO 8601 时间。计时为连续自然分钟，适用于 24×7 服务承诺。涉及工作时间暂停或节假日时先另行计算有效服务时间。
2. 自动回执不计为首响。以客户确实获得人工回复的时间为准，未回复使用 config.as_of 观察点。
3. 各优先级时限由用户提供。刚好等于时限的已回复工单算达标，未回复工单算即将超时。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"as_of": "2026-11-30T07:00:00Z", "minutes": {"P1": 30, "P2": 90}, "near_minutes": 10}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table tickets=tickets.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
