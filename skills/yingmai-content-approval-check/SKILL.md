---
name: "yingmai-content-approval-check"
display_name: "营销内容发布审批检查"
display_name_en: "Content Approval Check"
description: "核对营销素材的最终版本、审批记录和素材授权标识，列出缺批、旧批和确认失败。 Verify that required reviews match each marketing asset's final revision, with evidence and rights checks."
description_zh: "核对营销素材的最终版本、审批记录和素材授权标识，列出缺批、旧批和确认失败。"
description_en: "Verify that required reviews match each marketing asset's final revision, with evidence and rights checks."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验营销内容发布审批检查并解读每条异常证据。"
  - "按字段约定整理我的 assets、approvals 导出数据，生成营销内容发布审批检查报告。"
  - "复核营销内容发布审批检查报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Content Approval Check sample and explain the evidence for each exception."
  - "Map my assets and approvals exports to the input contract and build a Content Approval Check report."
  - "Review the flagged rows in my Content Approval Check report, trace them to the input, and list follow-up checks."
---
# 营销内容发布审批检查

核对营销素材的最终版本、审批记录和素材授权标识，列出缺批、旧批和确认失败。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `assets` 包含 `id`, `revision`, `rights_evidence`。
- `approvals` 包含 `asset_id`, `revision`, `role`, `result`, `evidence`。

配置样例：`{"required_roles": ["运营", "品牌"]}`。


## 办理流程

1. 对齐文件或固定快照的版本号。修改了文字、图片或媒体，即重新请求需要复核的角色批准。
2. 每个物料和版本每个审批角色仅保留一个最终结论。approved 必须附真实记录锚点。使用 approved、rejected 或 pending。
3. 授权凭证用内部资料编号或书面许可位置。脚本检查是否填写及版本匹配。授权范围、本地平台要求和发布决定由负责人确认。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"required_roles": ["运营", "品牌"]}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table assets=assets.csv --table approvals=approvals.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
