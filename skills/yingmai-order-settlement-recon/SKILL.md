---
name: "yingmai-order-settlement-recon"
display_name: "影脉订单结算与分笔对账"
display_name_en: "Order Settlement Reconciliation"
description: "对齐订单与渠道打款流水并汇总分笔，定位少打、超打、缺打款和孤立打款记录。 Reconcile ecommerce orders and channel payouts, aggregating split lines and flagging mismatches and missing matches."
description_zh: "对齐订单与渠道打款流水并汇总分笔，定位少打、超打、缺打款和孤立打款记录。"
description_en: "Reconcile ecommerce orders and channel payouts, aggregating split lines and flagging mismatches and missing matches."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验影脉订单结算与分笔对账并解读每条异常证据。"
  - "按字段约定整理我的 orders、payouts 导出数据，生成影脉订单结算与分笔对账报告。"
  - "复核影脉订单结算与分笔对账报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Order Settlement Reconciliation sample and explain the evidence for each exception."
  - "Map my orders and payouts exports to the input contract and build a Order Settlement Reconciliation report."
  - "Review the flagged rows in my Order Settlement Reconciliation report, trace them to the input, and list follow-up checks."
---
# 影脉订单结算与分笔对账

对齐订单与渠道打款流水并汇总分笔，定位少打、超打、缺打款和孤立打款记录。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `orders` 包含 `order_id`, `currency`, `gross`, `refund`, `fees`。
- `payouts` 包含 `line_id`, `order_id`, `currency`, `amount`。

配置样例：`{"tolerances": {"CNY": "0.01"}}`。


## 办理流程

1. 以订单号和币种配对，gross 为商品总额，refund 和 fees 为正值扣减。payouts.amount 为带符号的实际转入值。先确认输入周期按结算而非下单日期切分。
2. 一笔打款拆为多个流水时保留独立 line_id。同流水编号不能重复。每个币种的 tolerances 应按最小结算单位指定。
3. 跨期、调账、退款冲正和币种错误应保留异常原因，不直接补算。多币种报告不跨币种加总。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"tolerances": {"CNY": "0.01"}}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table orders=orders.csv --table payouts=payouts.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
