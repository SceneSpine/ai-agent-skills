# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

## 1. Python

要求 Python 3.9+，全部脚本仅用标准库：

```bash
python3 --version
```

## 2. SceneSpine Key

```bash
mkdir -p ~/.config/scenespine
chmod 700 ~/.config/scenespine
printf '%s\n' 'ss_live_你的KEY' > ~/.config/scenespine/api_key
chmod 600 ~/.config/scenespine/api_key
python3 scripts/comic_gateway.py balance
```

不要把 Key 写入 SKILL.md、聊天或 Git。

## 3. 费用门禁

- 只允许 `prod_50ad2d0cb757` + `1K/low`，每张 3 积分。
- 若报 “Cost guard”，检查是否设置了旧模型或高档位环境变量。
- 每个 Skill 最多 3 张付费图（含角色定妆与图标）；不要为变体额外生成。

## 4. 角色图

- PNG/JPEG；WebP 先转 PNG。
- 换角色图必须新建计划，否则 SHA-256 校验会拒绝。
- 真人照片必须有肖像授权；无法确认时用虚构成年角色。

## 5. 渲染

- HTML/SVG 必定输出；PNG 需要 Chrome/Chromium。
- 没有浏览器时不要声称已生成 PNG。

## 6. 网络

国内接口超时先检查代理绕过；`unset HTTP_PROXY HTTPS_PROXY ALL_PROXY` 后重试。任务超时不要重复提交。

## 7. 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：`https://scenespine.cn`
- 邮箱：`contact@scenespine.cn`
