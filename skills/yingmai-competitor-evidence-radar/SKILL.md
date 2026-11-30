---
name: "yingmai-competitor-evidence-radar"
display_name: "竞品功能证据雷达"
display_name_en: "Competitor Evidence Radar"
description: "按竞品和功能记录官网证据、验证日期与适用版本，标出过期、冲突和未验证的判断。 Track competitor features against dated first-party evidence, surfacing stale, conflicting, or unknown findings."
description_zh: "按竞品和功能记录官网证据、验证日期与适用版本，标出过期、冲突和未验证的判断。"
description_en: "Track competitor features against dated first-party evidence, surfacing stale, conflicting, or unknown findings."
version: "1.0.0"
author: "影脉科技（Harvey AI 工程与效率工坊）"
examples_zh:
  - "运行内置示例，体验竞品功能证据雷达并解读每条异常证据。"
  - "按字段约定整理我的 observations 导出数据，生成竞品功能证据雷达报告。"
  - "复核竞品功能证据雷达报告里待处理的记录，帮我追溯输入并列出下一步核查项。"
examples_en:
  - "Run the bundled Competitor Evidence Radar sample and explain the evidence for each exception."
  - "Map my observations exports to the input contract and build a Competitor Evidence Radar report."
  - "Review the flagged rows in my Competitor Evidence Radar report, trace them to the input, and list follow-up checks."
---
# 竞品功能证据雷达

按竞品和功能记录官网证据、验证日期与适用版本，标出过期、冲突和未验证的判断。

## 输入契约

逐表核对字段和记录范围。使用 JSON 时，每个表名对应一个对象数组。使用 CSV 时，使用 UTF-8，保持英文列名和文本编号。
- `observations` 包含 `id`, `competitor`, `feature`, `scope`, `status`, `observed`, `url`, `evidence`。

配置样例：`{"as_of": "2026-11-30", "max_age_days": 45}`。


## 办理流程

1. 优先引用公开可访问的产品文档、定价页或直接演示。逐条记录支持依据、观察日、地区、版本或价格档位，避免把不同范围的冲突相互覆盖。
2. 未找到证据填 unknown。只有明确说明不支持或经过合理的直接验证才填 no。同范围新证据互相矛盾时，两条都保留。
3. 脚本不会请求网络，也不核验链接页面。人工抽取或外部检索后填结构化记录，复查 URL 和证据原文再给结论。

用 [输入样例](assets/sample.json) 映射数据。对未确认的内容保留待核实说明。脚本报输入错误时先修正源数据或配置。

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

也可用 `--table` 导入各表的 CSV。把 `{"config": {"as_of": "2026-11-30", "max_age_days": 45}}` 写入 config.json，按需修改，再执行：

```bash
python3 scripts/run.py --input config.json --table observations=observations.csv --output result.json --html report.html
```

## 交付

交付结构化 JSON 和可离线打开的 HTML 核查单。根据原始记录复核报告中的风险和待确认项，说明数据日期、规则和限制。空结果应先核对输入范围。

## 配置与支持

查阅 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md)。本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [企微二维码](references/wecom-support-qr.jpg)
