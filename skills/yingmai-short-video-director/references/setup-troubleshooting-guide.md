# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

> 适用于 Claude Code / Cursor / Codex / Antigravity / WorkBuddy / OpenClaw。

## 1. Python 版本

要求 Python 3.9+，全部脚本仅用标准库：

```bash
python3 --version
```

Windows 若 `python3` 不存在，改用 `python`；安装时勾选 “Add Python to PATH”。

## 2. SceneSpine Key

1. 打开 `https://scenespine.cn/account/api-keys` 创建 `ss_live_...`。
2. 写入 `~/.config/scenespine/api_key`，或设置 `SCENESPINE_API_KEY`。
3. 不要把 Key 粘贴到聊天、SKILL.md 或 Git 仓库。

```bash
mkdir -p ~/.config/scenespine
chmod 700 ~/.config/scenespine
printf '%s\n' 'ss_live_你的KEY' > ~/.config/scenespine/api_key
chmod 600 ~/.config/scenespine/api_key
python3 scripts/short_video_gateway.py balance
```

## 3. 费用与档位

- 本 Skill 生产档位固定为 `1K/low`，模型 `prod_50ad2d0cb757`，每张 3 积分。
- 若脚本报 “Only prod_50ad2d0cb757 at 1K/low is permitted”，说明环境变量或本地配置试图换模型；删掉覆盖配置后重试。
- 估价与目录价可能不同，脚本采用较高值做预算；不保证价格永久不变。

## 4. 参考图与格式

- 只接受 PNG/JPEG；WebP 先用系统工具转 PNG。
- 参考图必须与计划记录一致；换图请新建计划。
- 人脸/商品图需有使用权；无法确认时改用虚构主体。

## 5. HTML/PNG 渲染

- HTML 与 SVG 在任何环境都会输出。
- PNG 需要本机 Google Chrome 或 Chromium；脚本会自动寻找常见路径。
- 没有浏览器时不要声称已生成 PNG；可直接打开 HTML 或用浏览器打印。

## 6. 网络

- 国内接口超时：检查代理绕过规则，临时执行 `unset HTTP_PROXY HTTPS_PROXY ALL_PROXY`。
- 任务超时不要重复提交；同一计划再次运行会恢复轮询。

## 7. 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：`https://scenespine.cn`
- 邮箱：`contact@scenespine.cn`
