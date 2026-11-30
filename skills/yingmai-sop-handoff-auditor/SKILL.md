---
name: "yingmai-sop-handoff-auditor"
display_name: "流程交接与 SOP 断点检查"
display_name_en: "SOP Handoff Auditor"
description: "检查流程步骤的前置依赖、交付物、角色、接收人和验收标准，发现循环与交接断点。 Audit a procedure for cyclic prerequisites, missing owners, handoff recipients, deliverables, and acceptance criteria."
description_zh: "检查流程步骤的前置依赖、交付物、角色、接收人和验收标准，发现循环与交接断点。"
description_en: "Audit a procedure for cyclic prerequisites, missing owners, handoff recipients, deliverables, and acceptance criteria."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验流程交接与 SOP 断点检查并解读每条异常证据。"
  - "按字段约定整理我的 steps 导出数据，生成流程交接与 SOP 断点检查报告。"
  - "复核流程交接与 SOP 断点检查报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled SOP Handoff Auditor sample and explain the evidence for each exception."
  - "Map my steps exports to the input contract and build a SOP Handoff Auditor report."
  - "Review the flagged rows in my SOP Handoff Auditor report, trace them to the input, and list follow-up checks."
---
# 流程交接与 SOP 断点检查

检查流程步骤的前置依赖、交付物、角色、接收人和验收标准，发现循环与交接断点。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `steps` 包含 `id`, `prerequisites`, `owner`, `receiver`, `artifact`, `acceptance`。

业务规则无需额外配置。


## 办理流程

1. 把原流程拆到交付物发生转移的节点，每行记录主责、接收方、可验收产物和通过标准。无下游的终点也应写明归档责任方。
2. prerequisites 以半角逗号列出前置步骤编号，必须是同一份输入中的步骤。循环处理时先确认实际顺序，再修订手册。
3. 验收标准需能被第三方观察，例如给出阈值、完成状态或证据位置。自动核查可发现空字段，语义有效性依赖业务确认。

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
python3 scripts/run.py --input config.json --table steps=steps.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
