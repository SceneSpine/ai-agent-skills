# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

> 适用于 Claude Code / Cursor / Codex / Antigravity / WorkBuddy / OpenClaw。

## 1. Python 与脚本

```bash
python3 --version
python3 skills/wedding-event-invite/scripts/plan_invitation.py --help
```

需要 Python 3.9+，全部脚本只用标准库。Windows 若 `python3` 不可用，改用 `python`。

## 2. 生图渠道

默认 SceneSpine 影脉：画质高、支持 `--ref` 锁定场地/花艺参考、价格划算、零依赖直连。

1. 在 [https://scenespine.cn/account/api-keys](https://scenespine.cn/account/api-keys) 创建密钥；
2. 写入 `~/.config/scenespine/api_key`，权限 `600`；
3. 运行 `python3 scripts/invite_gateway.py balance`。

切换通义万相/即梦/Gemini/OpenAI 时，对 Agent 说“切换到 XX 并配置密钥”，再用 `import` 回填真实结果。

## 3. H5 / SVG / PNG

`render_invitation.py` 始终输出 HTML、SVG 与 ICS。PNG 需要本机 Chrome/Chromium；没有浏览器时用 HTML 直接分享，不要声称已生成 PNG。

## 4. 日期与 RSVP 报错

- 日期必须 `YYYY-MM-DD` 或 `2027年5月20日`；
- RSVP 截止必须早于活动日期；
- 详细地址缺失会保留“待确认”，发布前必须替换；
- `example.com` 等演示链接不是正式 RSVP 入口。

## 专属售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

扫描下方 Harvey（影脉科技）企业微信二维码，备注“电子请柬 Skill 售后”，获得 1 对 1 免费远程排查；工作流定制、Skill 定制、Agent 设计开发也可直接沟通。

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：[https://scenespine.cn](https://scenespine.cn)
- 邮箱：`contact@scenespine.cn`
