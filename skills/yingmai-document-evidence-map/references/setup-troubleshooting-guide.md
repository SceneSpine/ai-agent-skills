# 文档主张与证据对照 · 5 分钟避坑配置指南

1. 确认 `python3 --version` 为 3.9 或更高。Windows 可使用 `python`。脚本仅依赖标准库。
2. 进入当前技能目录，先运行 `python3 scripts/run.py --html sample-report.html`。浏览器即可离线阅读 HTML。
3. CSV 转成 UTF-8，表头只出现一次。复制 [输入样例](../assets/sample.json) 的结构及大小写。保留编号前导零。
4. 遇到字段、重复编号或日期报错，核对提示对应的表和记录。输出以新文件名创建，若文件已存在，请指定新路径。
5. 确认以下业务条件：记录能独立核对的来源名称、版本和页码或段落号。一个来源的多个段落只计一个来源。转引需合并到实际原始出处。

本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。

![Harvey 企业微信二维码](./wecom-support-qr.jpg)

影脉科技 Harvey · contact@scenespine.cn
