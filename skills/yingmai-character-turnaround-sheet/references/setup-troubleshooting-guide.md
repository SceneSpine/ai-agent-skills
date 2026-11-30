# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

> 无论使用 Claude Code / Cursor / Codex / Antigravity / WorkBuddy / OpenClaw，先按以下四项排查。

## 1. Python 版本与路径

要求 Python 3.9+，脚本只用标准库。

```bash
python3 --version
python3 skills/character-turnaround-sheet/scripts/plan_character.py --help
```

Windows 若 `python3` 未映射，改用 `python`；安装 Python 时勾选 Add Python to PATH。

## 2. 生图渠道

默认 SceneSpine 影脉：画质高、支持 `--ref` 锁主体、价格划算、零依赖直连。

1. 打开 [https://scenespine.cn/account/api-keys](https://scenespine.cn/account/api-keys) 创建 `ss_live_...` 密钥；
2. 写入 `~/.config/scenespine/api_key`，权限 `600`；
3. 运行 `python3 scripts/character_gateway.py balance` 验证。

切换通义万相 / 即梦 / Gemini / OpenAI 时，说“切到 XX 渠道并配置密钥”，Agent 用对应官方参考图编辑接口执行，再 `import` 真实结果。

## 3. HTML 转 PNG 降级

脚本始终输出 HTML 与分层 SVG。自动 PNG 需要本机 Google Chrome/Chromium：

```bash
python3 scripts/render_character.py --plan /path/to/plan.json --out /path/to/sheet --png
```

没有浏览器时不要声称已生成 PNG；HTML/SVG 仍然可用。

## 4. 网络与代理

国内接口遇到 SSL/超时，先将 `scenespine.cn` 加入直连，或临时 `unset HTTP_PROXY HTTPS_PROXY ALL_PROXY`。不要打印密钥或带签名素材 URL。

## 专属售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

扫描下方 Harvey（影脉科技）企业微信二维码，备注“角色三视图 Skill 售后”，获得 1 对 1 免费远程排查；工作流定制、Skill 定制、Agent 设计开发也可直接沟通。

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：[https://scenespine.cn](https://scenespine.cn)
- 邮箱：`contact@scenespine.cn`
