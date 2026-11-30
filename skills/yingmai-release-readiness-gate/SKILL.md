---
name: "yingmai-release-readiness-gate"
display_name: "版本发布准备度门禁"
display_name_en: "Release Readiness Gate"
description: "逐项核对发布检查清单的证据、目标版本和有效时限，给出可复核的上线建议。 Check release controls for evidence, release revision, and expiration, producing a reviewable go/no-go recommendation."
description_zh: "逐项核对发布检查清单的证据、目标版本和有效时限，给出可复核的上线建议。"
description_en: "Check release controls for evidence, release revision, and expiration, producing a reviewable go/no-go recommendation."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验版本发布准备度门禁并解读每条异常证据。"
  - "按字段约定整理我的 checks 导出数据，生成版本发布准备度门禁报告。"
  - "复核版本发布准备度门禁报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Release Readiness Gate sample and explain the evidence for each exception."
  - "Map my checks exports to the input contract and build a Release Readiness Gate report."
  - "Review the flagged rows in my Release Readiness Gate report, trace them to the input, and list follow-up checks."
---
# 版本发布准备度门禁

逐项核对发布检查清单的证据、目标版本和有效时限，给出可复核的上线建议。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `checks` 包含 `gate`, `state`, `revision`, `checked`, `evidence`。

配置样例：`{"revision": "v2.3.0", "as_of": "2026-11-30T07:00:00Z", "required_gates": ["rollback", "smoke", "monitoring"], "max_age_hours": 24}`。


## 办理流程

1. 配置发布版本、必检门禁和最大证据时效。不同环境的构建或制品不共用记录，准备输入时确认对应部署目标。
2. 每个门禁仅记录目标评审所用的最新证据。使用 pass、fail、pending。通过需同时具备有效版本、时间和证据锚点。
3. 报告用于评审。任一必检不符合时汇总结论为暂缓；全部符合只代表记录齐全，发布授权仍由负责人进行。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"revision": "v2.3.0", "as_of": "2026-11-30T07:00:00Z", "required_gates": ["rollback", "smoke", "monitoring"], "max_age_hours": 24}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table checks=checks.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
