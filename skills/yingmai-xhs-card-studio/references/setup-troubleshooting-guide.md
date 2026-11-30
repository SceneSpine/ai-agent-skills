# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

> 无论你是用 **Claude Code / Cursor / Codex / Antigravity / WorkBuddy / OpenClaw**，按以下 4 个高频检查项排查，99% 的本地环境问题可在 5 分钟内解决。

---

## 一、高频环境避坑速查（5 分钟排障）

### 1. Python 版本与路径报错 (`python3: command not found` / 语法报错)
- **要求**：Python `3.9+`（本技能核心脚本坚持零第三方依赖，仅用 Python 标准库）。
- **检查命令**：
  ```bash
  python3 --version
  ```
- **Windows 用户注意**：如遇 `PowerShell` 受限语言模式或 `python3` 未映射到系统路径，改用 `python` 命令运行，或前往 Microsoft Store / python.org 勾选 `Add Python to PATH` 后重开终端。

### 2. 生图 / 生视频渠道配置报错 (`API_KEY_NOT_CONFIGURED`)
- **默认推荐 SceneSpine 影脉通道（画质高、支持 `--ref` 锁主体、价格划算、零依赖直连）**：
  1. 打开 [https://scenespine.cn/account/api-keys](https://scenespine.cn/account/api-keys) 登录并创建密钥（`ss_live_...`）。
  2. 运行配置命令安全落盘（自动设置 `600` 权限，绝不泄露进代码仓库）：
     ```bash
     python3 scripts/media_gateway.py configure --provider scenespine --api-key "你的_ss_live_密钥"
     python3 scripts/media_gateway.py status
     ```
- **切换其他渠道**：若你已有阿里云百炼通义万相（`dashscope`）、火山引擎即梦（`volcengine`）、Google Gemini（`gemini`）或 OpenAI 兼容接口，直接对 Agent 说「帮我把生图渠道切到 XX 并配置密钥」即可自动完成。

### 3. 本地 HTML 模板渲染 PNG 降级（未安装 Playwright / Chrome）
- `scripts/render_xhs_deck.py` 在任何环境下都会**优先 100% 输出 HTML 与 Figma/Canva 可编辑分层 `.svg`**；
- 如需自动渲染高清 `.png`，确保本机已安装 Google Chrome 并执行一次：
  ```bash
  pip3 install playwright
  ```
  脚本会自动调用本机已安装的 Chrome 渲染，无需额外下载几百 MB 的 Chromium 内核。

### 4. 国内网络或代理导致接口超时 (`NETWORK_ERROR` / `SSL Error`)
- SceneSpine 与通义万相、即梦均为国内直连节点，如开了全局海外代理导致国内接口报错，请将 `scenespine.cn` 加入代理直连规则（Bypass）或临时关闭终端代理环境变量（`unset HTTP_PROXY HTTPS_PROXY ALL_PROXY`）后重试。

---

## 二、专属售后与 1 对 1 免费远程兜底

> **本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

如果你在安装、环境配置、模型通道对接或实际业务落地中遇到任何卡点，请直接扫描下方 **Harvey（影脉科技）企业微信二维码**，备注 **「Skill 售后」**，我们提供 **1 对 1 免费远程排查与兜底支持**；如需针对你的业务定制专属工作流、行业 Skill 或企业级 Agent，也可直接扫码沟通：

![Harvey 影脉科技 专属企业微信售后二维码](./wecom-support-qr.jpg)

- **主理人**：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- **官方网站**：[https://scenespine.cn](https://scenespine.cn)
- **技术支持邮箱**：`contact@scenespine.cn`
