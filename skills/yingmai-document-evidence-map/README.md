# 文档主张与证据对照 · Document Evidence Map

根据主张表与引用表，定位无引文、反证和来源重复，交付逐条可回查的证据对照表。

![从内置模拟业务样例生成的运行报告](../../docs/images/skills/yingmai-document-evidence-map-showcase.png)

## 5 分钟体验

先在技能目录运行内置样例。

```bash
python3 scripts/run.py --output sample-result.json --html sample-report.html
```

使用同样的结构处理业务输入时，运行下面的命令。

```bash
python3 scripts/run.py --input input.json --output result.json --html report.html
```

输入契约、CSV 映射及业务规则详见 [SKILL.md](SKILL.md)。

## 调用案例

- 运行内置示例，体验文档主张与证据对照并解读每条异常证据。
- 按字段约定整理我的 claims、citations 导出数据，生成文档主张与证据对照报告。
- 复核文档主张与证据对照报告里待处理的记录，帮我追溯输入并列出下一步核查项。

## 文件结构

```text
yingmai-document-evidence-map/
├── SKILL.md
├── README.md
├── scripts/run.py
├── templates/report.html
├── assets/sample.json
├── assets/sample-result.json
└── references/
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 支持

Python 3.9+，无需第三方依赖或 API 密钥。终端命令之外，也可由支持 Agent Skills 和本地脚本执行的 Agent 调用。

本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。 [5 分钟避坑配置指南](references/setup-troubleshooting-guide.md) · [企微二维码](references/wecom-support-qr.jpg)
