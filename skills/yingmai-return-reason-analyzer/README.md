# 电商退货原因与高发 SKU · Return Reason Analyzer

按发货批次和 SKU 计算退货率，拆解主因、退货结构与样本不足，并核查输入口径。

![从内置模拟业务样例生成的运行报告](../../docs/images/skills/yingmai-return-reason-analyzer-showcase.png)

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

- 运行内置示例，体验电商退货原因与高发 SKU并解读每条异常证据。
- 按字段约定整理我的 shipments、returns 导出数据，生成电商退货原因与高发 SKU报告。
- 复核电商退货原因与高发 SKU报告里待处理的记录，帮我追溯输入并列出下一步核查项。

## 文件结构

```text
yingmai-return-reason-analyzer/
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
