# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

## 1. Python

```bash
python3 --version
```

要求 Python 3.9+，脚本仅用标准库。

## 2. SceneSpine Key

```bash
mkdir -p ~/.config/scenespine
chmod 700 ~/.config/scenespine
printf '%s\n' 'ss_live_你的KEY' > ~/.config/scenespine/api_key
chmod 600 ~/.config/scenespine/api_key
python3 scripts/picture_book_gateway.py balance
```

## 3. 费用

- 只允许 `prod_50ad2d0cb757` + `1K/low`，每张 3 积分。
- 封面 + 2 张样页 = 3 张；不要为“再试一版”额外生成。
- 若报预算错误，检查 `--reference-paid-count` 是否为 1。

## 4. 文本报错

- 中文超龄：缩短句子，不要改大 `--age` 规避。
- 英文含中文：补齐 `--setting-en/problem-en/companion-en/magic-en`。
- 敏感词：换具体、温和的表达；不要用死亡/血腥/怪物吞人。

## 5. PDF/PNG

- HTML/SVG 必定输出；PDF/PNG 需要 Chrome/Chromium。
- 210mm 方册依赖 `@page`；若打印机缩放，选择“实际大小/100%”。

## 6. 售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：`https://scenespine.cn`
- 邮箱：`contact@scenespine.cn`
