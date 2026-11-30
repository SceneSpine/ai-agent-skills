---
name: "yingmai-meeting-action-ledger"
display_name: "影脉会议行动项与证据台账"
display_name_en: "Meeting Action Ledger"
description: "从会议纪要或行动项表整理负责人、截止日期和逐条证据，识别缺失、逾期和重复编号。 Audit action items from meeting notes or exports for owners, due dates, evidence, overdue work, and duplicate IDs."
description_zh: "从会议纪要或行动项表整理负责人、截止日期和逐条证据，识别缺失、逾期和重复编号。"
description_en: "Audit action items from meeting notes or exports for owners, due dates, evidence, overdue work, and duplicate IDs."
version: "1.0.1"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验影脉会议行动项与证据台账并解读每条异常证据。"
  - "按字段约定整理我的 actions 导出数据，生成影脉会议行动项与证据台账报告。"
  - "复核影脉会议行动项与证据台账报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Meeting Action Ledger sample and explain the evidence for each exception."
  - "Map my actions exports to the input contract and build a Meeting Action Ledger report."
  - "Review the flagged rows in my Meeting Action Ledger report, trace them to the input, and list follow-up checks."
---
# 影脉会议行动项与证据台账

从会议纪要或行动项表整理负责人、截止日期和逐条证据，识别缺失、逾期和重复编号。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `actions` 包含 `id`, `action`, `owner`, `due`, `state`, `evidence`。

配置样例：`{"as_of": "2026-11-30"}`。


## 办理流程

1. 从转写稿抽取行动项时，保留段落号或时间戳。讨论、建议和明确承诺需区分。同一承诺多次出现时记录首次承诺与最近一次改动的证据。
2. 责任人需有明确证据。仅提到团队时保留团队名称并注明尚未落实到个人。日期仅在会议日期和时区确定时解析相对表达。
3. 仅 open、done、cancelled 是有效状态。当天到期仍可执行，过了截止日才标记逾期。复查通知或分派需要用户另行授权。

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
python3 scripts/run.py --input config.json --table actions=actions.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
