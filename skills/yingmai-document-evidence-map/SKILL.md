---
name: "yingmai-document-evidence-map"
display_name: "文档主张与证据对照"
display_name_en: "Document Evidence Map"
description: "根据主张表与引用表，定位无引文、反证和来源重复，交付逐条可回查的证据对照表。 Map document claims to source citations, surfacing missing support, contradictions, and repeated citations."
description_zh: "根据主张表与引用表，定位无引文、反证和来源重复，交付逐条可回查的证据对照表。"
description_en: "Map document claims to source citations, surfacing missing support, contradictions, and repeated citations."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验文档主张与证据对照并解读每条异常证据。"
  - "按字段约定整理我的 claims、citations 导出数据，生成文档主张与证据对照报告。"
  - "复核文档主张与证据对照报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Document Evidence Map sample and explain the evidence for each exception."
  - "Map my claims and citations exports to the input contract and build a Document Evidence Map report."
  - "Review the flagged rows in my Document Evidence Map report, trace them to the input, and list follow-up checks."
---
# 文档主张与证据对照

根据主张表与引用表，定位无引文、反证和来源重复，交付逐条可回查的证据对照表。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `claims` 包含 `id`, `claim`。
- `citations` 包含 `claim_id`, `source`, `anchor`, `stance`, `excerpt`。

配置样例：`{"min_sources": 2}`。


## 办理流程

1. 记录能独立核对的来源名称、版本和页码或段落号。一个来源的多个段落只计一个来源。转引需合并到实际原始出处。
2. 逐引文判断 supports、contradicts 或 context，保留短引文。原文无法获取时继续列为待核实。
3. 有反证时优先说明冲突条件，按版本、主体、覆盖范围和生效日期比较。不要用数量压过直接的反证。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"min_sources": 2}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table claims=claims.csv --table citations=citations.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
