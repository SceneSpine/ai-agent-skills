---
name: "yingmai-campaign-budget-pacing"
display_name: "营销投放预算进度核查"
display_name_en: "Campaign Budget Pacing"
description: "对照活动周期、已过天数和实耗金额，计算计划进度差，并区分预算已超与花费过慢。 Measure campaign budget pacing against calendar progress and flag overspend, underspend, and post-window variance."
description_zh: "对照活动周期、已过天数和实耗金额，计算计划进度差，并区分预算已超与花费过慢。"
description_en: "Measure campaign budget pacing against calendar progress and flag overspend, underspend, and post-window variance."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验营销投放预算进度核查并解读每条异常证据。"
  - "按字段约定整理我的 campaigns 导出数据，生成营销投放预算进度核查报告。"
  - "复核营销投放预算进度核查报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Campaign Budget Pacing sample and explain the evidence for each exception."
  - "Map my campaigns exports to the input contract and build a Campaign Budget Pacing report."
  - "Review the flagged rows in my Campaign Budget Pacing report, trace them to the input, and list follow-up checks."
---
# 营销投放预算进度核查

对照活动周期、已过天数和实耗金额，计算计划进度差，并区分预算已超与花费过慢。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `campaigns` 包含 `id`, `start`, `end`, `budget`, `actual`。

配置样例：`{"as_of": "2026-11-30", "tolerance_pct": "0.12", "currency": "CNY"}`。


## 办理流程

1. 观察日是已收齐花费的最后一个自然日。起止日都算在内。所有行使用同一币种，未出账和返点的口径先对齐。
2. 该技能使用匀速基准，容差是预算百分比点。若活动按日预先分配，应使用用户的计划曲线另算。
3. 报告归纳加速、暂停或核账的候选项。实际调预算前先检查转化数据、投放节奏和业务限制。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"as_of": "2026-11-30", "tolerance_pct": "0.12", "currency": "CNY"}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table campaigns=campaigns.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
