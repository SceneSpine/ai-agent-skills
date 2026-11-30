---
name: "yingmai-acceptance-trace-matrix"
display_name: "需求验收追踪矩阵"
display_name_en: "Acceptance Trace Matrix"
description: "对齐需求清单与验收记录，标出无用例、无凭证、失败和未运行的验收项。 Map requirements to acceptance evidence and flag missing cases, missing artifacts, failures, and unrun checks."
description_zh: "对齐需求清单与验收记录，标出无用例、无凭证、失败和未运行的验收项。"
description_en: "Map requirements to acceptance evidence and flag missing cases, missing artifacts, failures, and unrun checks."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验需求验收追踪矩阵并解读每条异常证据。"
  - "按字段约定整理我的 requirements、cases 导出数据，生成需求验收追踪矩阵报告。"
  - "复核需求验收追踪矩阵报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Acceptance Trace Matrix sample and explain the evidence for each exception."
  - "Map my requirements and cases exports to the input contract and build a Acceptance Trace Matrix report."
  - "Review the flagged rows in my Acceptance Trace Matrix report, trace them to the input, and list follow-up checks."
---
# 需求验收追踪矩阵

对齐需求清单与验收记录，标出无用例、无凭证、失败和未运行的验收项。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `requirements` 包含 `id`, `criterion`, `mandatory`。
- `cases` 包含 `id`, `requirement_id`, `result`, `evidence`。

业务规则无需额外配置。


## 办理流程

1. 先确定验收范围和必验项。一条用例应绑定可独立验收的一条需求，多条用例分别提供证据。
2. 使用 pass、fail、blocked、not_run 四种当前结果，每个用例编号仅保留一次目标版本的结果。历史运行记录移到附表。
3. 失败先于缺失进行处理。必验项缺用例或缺可核对凭证时，保持未通过状态。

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
python3 scripts/run.py --input config.json --table requirements=requirements.csv --table cases=cases.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
