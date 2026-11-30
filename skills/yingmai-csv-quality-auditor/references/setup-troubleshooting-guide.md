# CSV 数据交付质检 · 5 分钟避坑配置指南

1. 确认 `python3 --version` 为 3.9 或更高。Windows 可使用 `python`。脚本仅依赖标准库。
2. 进入当前技能目录，先运行 `python3 scripts/run.py --html sample-report.html`。浏览器即可离线阅读 HTML。
3. CSV 转成 UTF-8，表头只出现一次。复制 [输入样例](../assets/sample.json) 的结构及大小写。保留编号前导零。
4. 遇到字段、重复编号或日期报错，核对提示对应的表和记录。输出以新文件名创建，若文件已存在，请指定新路径。
5. 确认以下业务条件：先确定身份键及字段规则。默认保留原值，只去除用于比较的首尾空白。身份证明、编号、邮编等字段保持文本。

本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底。

![Harvey 企业微信二维码](./wecom-support-qr.jpg)

影脉科技 Harvey · contact@scenespine.cn
