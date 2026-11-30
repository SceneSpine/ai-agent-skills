---
name: "yingmai-renewal-calendar-auditor"
display_name: "合同续期与通知日历"
display_name_en: "Renewal Calendar Auditor"
description: "根据已确认的到期日和通知条件倒推自然日截止日期，发现漏填通知规则、负责人缺失和临期。 Compute calendar-day renewal notice deadlines from confirmed terms, flagging missing notice rules, owners, and approaching dates."
description_zh: "根据已确认的到期日和通知条件倒推自然日截止日期，发现漏填通知规则、负责人缺失和临期。"
description_en: "Compute calendar-day renewal notice deadlines from confirmed terms, flagging missing notice rules, owners, and approaching dates."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验合同续期与通知日历并解读每条异常证据。"
  - "按字段约定整理我的 agreements 导出数据，生成合同续期与通知日历报告。"
  - "复核合同续期与通知日历报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Renewal Calendar Auditor sample and explain the evidence for each exception."
  - "Map my agreements exports to the input contract and build a Renewal Calendar Auditor report."
  - "Review the flagged rows in my Renewal Calendar Auditor report, trace them to the input, and list follow-up checks."
---
# 合同续期与通知日历

根据已确认的到期日和通知条件倒推自然日截止日期，发现漏填通知规则、负责人缺失和临期。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `agreements` 包含 `id`, `expires`, `notice_days`, `owner`, `evidence`。

配置样例：`{"as_of": "2026-11-30", "warning_days": 14}`。


## 办理流程

1. 该过程只用于已确认的自然日通知规则。工作日、送达视为生效、发件时区、节假日和特殊条款须由使用者先核对。
2. 从到期日向前倒推 notice_days。缺通知期不能擅自补零，保留空值并提示补齐条文依据。
3. 报告是工作提醒。续签、退订、发送通知或法律解释需要依据自己的合同文本及授权开展。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"as_of": "2026-11-30", "warning_days": 14}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table agreements=agreements.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
