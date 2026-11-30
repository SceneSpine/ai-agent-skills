# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

## 1. Python 与 Chrome

```bash
python3 --version
ls "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

Python 3.9+；脚本仅用标准库。精确像素 PNG 需要 Chrome/Chromium；没有浏览器时仍输出 HTML/SVG。

## 2. SceneSpine Key

```bash
mkdir -p ~/.config/scenespine
chmod 700 ~/.config/scenespine
printf '%s\n' 'ss_live_你的KEY' > ~/.config/scenespine/api_key
chmod 600 ~/.config/scenespine/api_key
python3 scripts/cover_gateway.py balance
```

## 3. 费用

- 只允许 `prod_50ad2d0cb757` + `1K/low`，每张 3 积分。
- 三版 = 3 张底图；改标题不重新生成。
- 若报 “Cost guard”，检查是否设置了旧模型/高档位。

## 4. 文字溢出

- 标题 ≤16 字；超长会截断并加省略号，不要靠缩小字号硬塞。
- 3:4 封面标题 2 行；16:9 封面 1–2 行。
- 改 `templates/cover.html` 的字号/宽度后重新截图。

## 5. 截图尺寸不对

- 必须用 `--window-size=W,H` 且 body 无 margin。
- 封面容器固定 W×H；不要用 `transform: scale()`。
- 检查 `dimensions()` 输出是否等于平台像素。

## 6. 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：`https://scenespine.cn`
- 邮箱：`contact@scenespine.cn`
