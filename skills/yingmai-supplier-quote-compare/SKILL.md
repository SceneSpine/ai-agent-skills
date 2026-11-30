---
name: "yingmai-supplier-quote-compare"
display_name: "采购报价到岸成本比对"
display_name_en: "Supplier Quote Comparison"
description: "按照同一采购单位与指定汇率归一化报价，同时核对最小订购量、交期和报价有效期。 Normalize vendor quotes to comparable landed unit costs and flag minimum-order, lead-time, and validity conflicts."
description_zh: "按照同一采购单位与指定汇率归一化报价，同时核对最小订购量、交期和报价有效期。"
description_en: "Normalize vendor quotes to comparable landed unit costs and flag minimum-order, lead-time, and validity conflicts."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验采购报价到岸成本比对并解读每条异常证据。"
  - "按字段约定整理我的 quotes 导出数据，生成采购报价到岸成本比对报告。"
  - "复核采购报价到岸成本比对报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Supplier Quote Comparison sample and explain the evidence for each exception."
  - "Map my quotes exports to the input contract and build a Supplier Quote Comparison report."
  - "Review the flagged rows in my Supplier Quote Comparison report, trace them to the input, and list follow-up checks."
---
# 采购报价到岸成本比对

按照同一采购单位与指定汇率归一化报价，同时核对最小订购量、交期和报价有效期。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `quotes` 包含 `id`, `vendor`, `currency`, `unit_price`, `freight`, `other_cost`, `quantity`, `moq`, `lead_days`, `valid_until`。

配置样例：`{"as_of": "2026-11-30", "base": "CNY", "rates": {"CNY": "1", "USD": "7.10"}, "max_lead_days": 8, "quantity": 200}`。


## 办理流程

1. 所有报价需对应同一规格、同一目的地、同一订购量。运费和 other_cost 是整单费用，只录已知项目。缺税费、包装或保险口径时暂停排名。
2. rates 是一单位原币可兑换的目标币金额。记录报价日和汇率依据，固定基础币种汇率为 1。
3. 比较只覆盖已填报价，过期和不满足采购条件的报价仍显示成本并明确标记。中标判断另需质量、付款和履约验证。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"as_of": "2026-11-30", "base": "CNY", "rates": {"CNY": "1", "USD": "7.10"}, "max_lead_days": 8, "quantity": 200}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table quotes=quotes.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
