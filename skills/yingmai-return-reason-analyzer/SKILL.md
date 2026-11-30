---
name: "yingmai-return-reason-analyzer"
display_name: "电商退货原因与高发 SKU"
display_name_en: "Return Reason Analyzer"
description: "按发货批次和 SKU 计算退货率，拆解主因、退货结构与样本不足，并核查输入口径。 Analyze return rates by shipped cohort and SKU, with leading reasons, counts, and low sample warnings."
description_zh: "按发货批次和 SKU 计算退货率，拆解主因、退货结构与样本不足，并核查输入口径。"
description_en: "Analyze return rates by shipped cohort and SKU, with leading reasons, counts, and low sample warnings."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验电商退货原因与高发 SKU并解读每条异常证据。"
  - "按字段约定整理我的 shipments、returns 导出数据，生成电商退货原因与高发 SKU报告。"
  - "复核电商退货原因与高发 SKU报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Return Reason Analyzer sample and explain the evidence for each exception."
  - "Map my shipments and returns exports to the input contract and build a Return Reason Analyzer report."
  - "Review the flagged rows in my Return Reason Analyzer report, trace them to the input, and list follow-up checks."
---
# 电商退货原因与高发 SKU

按发货批次和 SKU 计算退货率，拆解主因、退货结构与样本不足，并核查输入口径。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `shipments` 包含 `sku`, `shipped_units`。
- `returns` 包含 `id`, `sku`, `reason`, `units`。

配置样例：`{"min_shipments": 30, "alert_rate": "0.10"}`。


## 办理流程

1. 发货量和退货量必须指同一发货批次。已发货观察窗口及已入库或已申请的退货状态需在报告注明。
2. 单行 returns 记录一个退货事件，按件数而非订单数计算。混合原因先选主因或拆成不同件数行，空原因保留为未归因。
3. 达到样本阈值后比较退货率。原因排名描述结构，仍需根据具体退货记录核对运营假设。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"min_shipments": 30, "alert_rate": "0.10"}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table shipments=shipments.csv --table returns=returns.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
