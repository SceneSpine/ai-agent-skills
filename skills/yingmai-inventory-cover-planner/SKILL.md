---
name: "yingmai-inventory-cover-planner"
display_name: "SKU 库存覆盖与补货量"
display_name_en: "SKU Inventory Cover Planner"
description: "按 SKU 和库位计算现货可售天数、预计到货前的缺口，以及目标覆盖期的补货参考量。 Estimate SKU location coverage, shortages before replenishment arrives, and suggested units for a target horizon."
description_zh: "按 SKU 和库位计算现货可售天数、预计到货前的缺口，以及目标覆盖期的补货参考量。"
description_en: "Estimate SKU location coverage, shortages before replenishment arrives, and suggested units for a target horizon."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验SKU 库存覆盖与补货量并解读每条异常证据。"
  - "按字段约定整理我的 stock 导出数据，生成SKU 库存覆盖与补货量报告。"
  - "复核SKU 库存覆盖与补货量报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled SKU Inventory Cover Planner sample and explain the evidence for each exception."
  - "Map my stock exports to the input contract and build a SKU Inventory Cover Planner report."
  - "Review the flagged rows in my SKU Inventory Cover Planner report, trace them to the input, and list follow-up checks."
---
# SKU 库存覆盖与补货量

按 SKU 和库位计算现货可售天数、预计到货前的缺口，以及目标覆盖期的补货参考量。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `stock` 包含 `sku`, `location`, `on_hand`, `reserved`, `sold`, `window_days`, `lead_days`, `buffer_days`, `inbound_units`, `inbound_days`。

业务规则无需额外配置。


## 办理流程

1. 按同一 SKU、同一库位统计。window_days 应覆盖足够代表性的销售周期，缺货期销量会压低日均消耗，需要补充独立需求估计。
2. inbound_days 表示距到货天数。只输入确认的一批到货，其他在途批次先单独表列。库存和销量以同一单位计。前置缺口指常规补货可用日前最大的累计缺口。
3. 报告只给数量参考。到货前缺口应先核实是否能加急或调拨，再考虑采购。零销量单独检查新品、停卖或缺货。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table stock=stock.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
