---
name: "yingmai-customer-feedback-triage"
display_name: "客户反馈优先级归并"
display_name_en: "Customer Feedback Triage"
description: "用明确的反馈主题映射汇总受影响账户、严重性和复核证据，产出可追溯的处理队列。 Aggregate normalized feedback themes by unique accounts and severity to create a traceable triage queue."
description_zh: "用明确的反馈主题映射汇总受影响账户、严重性和复核证据，产出可追溯的处理队列。"
description_en: "Aggregate normalized feedback themes by unique accounts and severity to create a traceable triage queue."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验客户反馈优先级归并并解读每条异常证据。"
  - "按字段约定整理我的 feedback 导出数据，生成客户反馈优先级归并报告。"
  - "复核客户反馈优先级归并报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Customer Feedback Triage sample and explain the evidence for each exception."
  - "Map my feedback exports to the input contract and build a Customer Feedback Triage report."
  - "Review the flagged rows in my Customer Feedback Triage report, trace them to the input, and list follow-up checks."
---
# 客户反馈优先级归并

用明确的反馈主题映射汇总受影响账户、严重性和复核证据，产出可追溯的处理队列。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `feedback` 包含 `id`, `account`, `theme`, `severity`, `evidence`。

配置样例：`{"escalate_accounts": 3, "severity_threshold": "high"}`。


## 办理流程

1. 先归并主题词表和同主体标识，并保留反馈编号。主题映射需要用户确认。同一客户多次提交的反馈条数保留，账户数去重。
2. 以可观察的影响定义 low、medium、high、critical。没有客户标识的记录不会增加独立账户数。
3. 严重故障与广泛影响两套条件分别触发优先处理。主题发现排序可作为排查依据，再与工单原文一起核对。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"escalate_accounts": 3, "severity_threshold": "high"}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table feedback=feedback.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
