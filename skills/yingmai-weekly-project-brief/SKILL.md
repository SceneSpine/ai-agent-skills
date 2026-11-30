---
name: "yingmai-weekly-project-brief"
display_name: "项目周报与阻塞清单"
display_name_en: "Weekly Project Brief"
description: "对比两期项目快照，标出新增、完成、阻塞、延期和移出范围的任务，生成周报底稿。 Compare two project snapshots to produce a weekly brief with completed, newly added, blocked, delayed, and removed work."
description_zh: "对比两期项目快照，标出新增、完成、阻塞、延期和移出范围的任务，生成周报底稿。"
description_en: "Compare two project snapshots to produce a weekly brief with completed, newly added, blocked, delayed, and removed work."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验项目周报与阻塞清单并解读每条异常证据。"
  - "按字段约定整理我的 prior、current 导出数据，生成项目周报与阻塞清单报告。"
  - "复核项目周报与阻塞清单报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Weekly Project Brief sample and explain the evidence for each exception."
  - "Map my prior and current exports to the input contract and build a Weekly Project Brief report."
  - "Review the flagged rows in my Weekly Project Brief report, trace them to the input, and list follow-up checks."
---
# 项目周报与阻塞清单

对比两期项目快照，标出新增、完成、阻塞、延期和移出范围的任务，生成周报底稿。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `prior` 包含 `id`, `owner`, `state`, `due`, `evidence`。
- `current` 包含 `id`, `owner`, `state`, `due`, `evidence`。

配置样例：`{"as_of": "2026-11-30"}`。


## 办理流程

1. 先确认两份快照的项目范围、日期和编号体系一致。取消的任务仍应出现在本期快照中，缺行单独标记为待核实。
2. 完成必须由明确的验收或关闭证据支持。完成项仍保留截止日变化，移出范围不计入完成量。
3. 用输出的风险项写周报开头，再列本周完成、有负责人和截止日的下一步，以及需要管理者拍板的问题。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"as_of": "2026-11-30"}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table prior=prior.csv --table current=current.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
