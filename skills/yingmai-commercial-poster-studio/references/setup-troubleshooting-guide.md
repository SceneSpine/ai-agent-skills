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
python3 scripts/poster_gateway.py balance
```

## 3. 费用

- 只允许 `prod_50ad2d0cb757` + `1K/low`，每张 3 积分。
- 三版 = 3 张底图；改字/改价不重新生成。
- 若报 “Cost guard”，检查是否设置了旧模型/高档位。

## 4. 信息不完整

脚本会拒绝缺时间/地点/优惠/CTA 的 brief。不要用“敬请期待”绕过；先向用户补齐，或明确写“详情到店咨询”。

## 5. 文字溢出

- 主标题 ≤16 字，2 行内；优惠 ≤28 字；小字 ≤54 字。
- 超长先改写，不要缩到 8px。
- 改模板字号后重新截图并检查安全区。

## 6. 印刷

1K 底图只适合屏幕；A3/易拉宝需更高分辨率重生成或专业放大。印刷前打样，红色/肤色/标签最易偏色。

## 7. 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：`https://scenespine.cn`
- 邮箱：`contact@scenespine.cn`
