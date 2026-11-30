# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

## 1. Python 与 ffmpeg

```bash
python3 --version
ffmpeg -version
```

Python 3.9+；脚本仅用标准库。单格裁切需要 ffmpeg；没有 ffmpeg 时仍可输出格图与 HTML，但不能声称已导出 16 张单格。

## 2. SceneSpine Key

```bash
mkdir -p ~/.config/scenespine
chmod 700 ~/.config/scenespine
printf '%s\n' 'ss_live_你的KEY' > ~/.config/scenespine/api_key
chmod 600 ~/.config/scenespine/api_key
python3 scripts/sticker_gateway.py balance
```

## 3. 费用

- 只允许 `prod_50ad2d0cb757` + `1K/low`，每张 3 积分。
- 每套最多 3 张付费图：参考图 + 格图 + 主视觉。
- 若报预算错误，检查 `--reference-paid-count` 是否与实际已生成张数一致。

## 4. 格图不合格

- 格子不均匀：重做整张格图，不要手工硬切 16 个错位格。
- 角色漂移：检查参考图是否上传；只用一张角色图。
- 背景不纯：提示词强调 uniform pure white，必要时保留白底并说明。
- 有文字：提示词加 no text/letters/numbers；后期不要用 OCR 硬修。

## 5. 去底

`render_sticker_pack.py` 默认 `colorkey=0xffffff:0.10:0.02`。若高光被误删，加 `--opaque` 保留白底；不要交付带白边的“透明图”。

## 6. 渲染

HTML/SVG 必定输出；PNG 需要 Chrome/Chromium。

## 7. 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：`https://scenespine.cn`
- 邮箱：`contact@scenespine.cn`
