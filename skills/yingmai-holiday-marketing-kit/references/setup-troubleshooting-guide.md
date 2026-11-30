# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

## 1. Python 与参数

```bash
python3 --version
python3 skills/holiday-marketing-kit/scripts/plan_holiday.py --help
```

需要 Python 3.9+。日期用 `YYYY-MM-DD`；农历节日必须由用户确认。

## 2. SceneSpine 生图

默认 SceneSpine 影脉：画质高、`--ref` 锁主体、价格划算、零依赖直连。

1. 创建密钥：[https://scenespine.cn/account/api-keys](https://scenespine.cn/account/api-keys)
2. 写入 `~/.config/scenespine/api_key`，权限 `600`
3. `python3 scripts/holiday_gateway.py balance` 验证

切换其他渠道时由 Agent 调用官方接口，再 `import` 回填。

## 3. 尺寸/渲染报错

- 3:4 = 1080×1440；9:16 = 1080×1920；16:9 = 1920×1080；1:1 = 1080×1080；
- PNG 需要 Chrome/Chromium；
- 没有浏览器时仍输出 HTML/SVG，不能声称已出 PNG；
- 文案超长先改文案，不要缩字号。

## 4. 节日日期

- 春节/中秋/端午/七夕必须确认当年日期；
- 节气日期是参考值，平台活动日以招商规则为准；
- 假倒计时和虚假库存属于违规表达。

## 专属售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

扫描下方 Harvey（影脉科技）企业微信二维码，备注“节日营销 Skill 售后”，获得 1 对 1 免费远程排查；工作流定制、Skill 定制、Agent 设计开发也可直接沟通。

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：[https://scenespine.cn](https://scenespine.cn)
- 邮箱：`contact@scenespine.cn`
