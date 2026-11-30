---
name: "yingmai-csv-quality-auditor"
display_name: "CSV 数据交付质检"
display_name_en: "CSV Quality Auditor"
description: "按字段规则核查 CSV 或 JSON 数据，定位主键重复、必填缺失、类型错误和枚举异常。 Audit CSV or JSON data against field rules and locate missing values, duplicate keys, type errors, and invalid categories."
description_zh: "按字段规则核查 CSV 或 JSON 数据，定位主键重复、必填缺失、类型错误和枚举异常。"
description_en: "Audit CSV or JSON data against field rules and locate missing values, duplicate keys, type errors, and invalid categories."
version: "1.0.1"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验CSV 数据交付质检并解读每条异常证据。"
  - "按字段约定整理我的 records 导出数据，生成CSV 数据交付质检报告。"
  - "复核CSV 数据交付质检报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled CSV Quality Auditor sample and explain the evidence for each exception."
  - "Map my records exports to the input contract and build a CSV Quality Auditor report."
  - "Review the flagged rows in my CSV Quality Auditor report, trace them to the input, and list follow-up checks."
---
# CSV 数据交付质检

按字段规则核查 CSV 或 JSON 数据，定位主键重复、必填缺失、类型错误和枚举异常。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `records` 包含 `partner`, `month`, `amount`, `stage`。

配置样例：`{"keys": ["partner", "month"], "fields": {"month": {"type": "date"}, "amount": {"required": true, "type": "decimal"}, "stage": {"choices": ["active", "inactive"]}}}`。

records 列名可自定义。上文列名只用于随附样例。


## 办理流程

1. 先确定身份键及字段规则。默认保留原值，只去除用于比较的首尾空白。身份证明、编号、邮编等字段保持文本。
2. 该技能使用自由字段表 records。config.keys 必填。config.fields 可以设置 required、choices 和 type，类型为 text、date、decimal 或 integer。
3. 输出行号为数据行序号，表头不计入。规则调整后重新运行，保留两次报告以核对异常变化。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"keys": ["partner", "month"], "fields": {"month": {"type": "date"}, "amount": {"required": true, "type": "decimal"}, "stage": {"choices": ["active", "inactive"]}}}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table records=records.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
