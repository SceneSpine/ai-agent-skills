---
name: "yingmai-incident-timeline-builder"
display_name: "生产事故时间线与响应间隔"
display_name_en: "Incident Timeline Builder"
description: "将事故事件统一为 UTC 顺序，核查时间与证据，计算侦测、确认和恢复的时间间隔。 Normalize incident events to UTC, identify evidence gaps, and calculate detection, acknowledgment, and recovery intervals."
description_zh: "将事故事件统一为 UTC 顺序，核查时间与证据，计算侦测、确认和恢复的时间间隔。"
description_en: "Normalize incident events to UTC, identify evidence gaps, and calculate detection, acknowledgment, and recovery intervals."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验生产事故时间线与响应间隔并解读每条异常证据。"
  - "按字段约定整理我的 events 导出数据，生成生产事故时间线与响应间隔报告。"
  - "复核生产事故时间线与响应间隔报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Incident Timeline Builder sample and explain the evidence for each exception."
  - "Map my events exports to the input contract and build a Incident Timeline Builder report."
  - "Review the flagged rows in my Incident Timeline Builder report, trace them to the input, and list follow-up checks."
---
# 生产事故时间线与响应间隔

将事故事件统一为 UTC 顺序，核查时间与证据，计算侦测、确认和恢复的时间间隔。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `events` 包含 `id`, `at`, `kind`, `detail`, `evidence`。

业务规则无需额外配置。


## 办理流程

1. 事件区分初次观察到影响 impact、侦测 detect、明确接手 ack、恢复 restore 与其他动作。所有时间含时区并保留证据路径。
2. 对于同一事故内二次恶化或重复恢复，分别注释各次经历。脚本使用第一个影响、侦测与响应确认，采用接手后最后一次已记录恢复。
3. 明示未确认的间隔。少时间点、缺日志或前后不符时保留原事件与缺口。根因判断需要独立证据。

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
python3 scripts/run.py --input config.json --table events=events.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
