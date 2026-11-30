---
name: "yingmai-kpi-variance-bridge"
display_name: "经营指标差异桥"
display_name_en: "KPI Variance Bridge"
description: "比较同口径目标和实际值，计算可加总指标的差额、变化率和各维度对总差额的贡献。 Compare actual and target values for additive KPIs, calculating variance, percent change, and contribution by segment."
description_zh: "比较同口径目标和实际值，计算可加总指标的差额、变化率和各维度对总差额的贡献。"
description_en: "Compare actual and target values for additive KPIs, calculating variance, percent change, and contribution by segment."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验经营指标差异桥并解读每条异常证据。"
  - "按字段约定整理我的 segments 导出数据，生成经营指标差异桥报告。"
  - "复核经营指标差异桥报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled KPI Variance Bridge sample and explain the evidence for each exception."
  - "Map my segments exports to the input contract and build a KPI Variance Bridge report."
  - "Review the flagged rows in my KPI Variance Bridge report, trace them to the input, and list follow-up checks."
---
# 经营指标差异桥

比较同口径目标和实际值，计算可加总指标的差额、变化率和各维度对总差额的贡献。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `segments` 包含 `segment`, `target`, `actual`。

配置样例：`{"precision_alert_pct": "0.1", "direction": "higher"}`。


## 办理流程

1. 先锁定周期、单位、币种和范围。收入、件数等可先按互斥维度拆分再相加。比率或客单价应保留原始分子与分母，交给另一口径处理。
2. direction 指定 higher 或 lower。precision_alert_pct 用小数设置相对不利差异阈值，例如 0.10 表示 10%。
3. 差额贡献以净差额为分母，正负抵消时单项可能超出 100%。目标为零、总差额为零或负目标引起的解释限制应单独说明。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"precision_alert_pct": "0.1", "direction": "higher"}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table segments=segments.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
