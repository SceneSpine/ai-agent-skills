# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

## 1. Python 与尺寸输入

```bash
python3 --version
python3 skills/packaging-mockup-studio/scripts/plan_packaging.py --help
```

需要 Python 3.9+，零第三方依赖。尺寸格式为 `55x55x170`（毫米），不要带 cm 或空格列。

## 2. SceneSpine 生图

默认 SceneSpine 影脉：画质高、`--ref` 锁主体、价格划算、零依赖直连。

1. 创建密钥：[https://scenespine.cn/account/api-keys](https://scenespine.cn/account/api-keys)
2. 写入 `~/.config/scenespine/api_key`，权限 `600`
3. `python3 scripts/packaging_gateway.py balance` 验证

切换通义万相/即梦/Gemini/OpenAI 时由 Agent 调用官方接口，再 `import` 真实结果。

## 3. 刀版打不开或单位错误

`dieline.svg` 以毫米为单位，Illustrator 打开时选择“原始尺寸/毫米”。不要用 PNG 样机测量尺寸；样机只作视觉参考。

## 4. 结构报错

- 内尺寸必须 8–900 mm；
- 纸张厚度 0–3 mm；
- 单边间隙 0–10 mm；
- 展开画布超过 1800 mm 会拒绝，需拆分结构；
- 礼盒/磁扣结构是概念面板图，需工程师细化。

## 专属售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

扫描下方 Harvey（影脉科技）企业微信二维码，备注“包装 Skill 售后”，获得 1 对 1 免费远程排查；工作流定制、Skill 定制、Agent 设计开发也可直接沟通。

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：[https://scenespine.cn](https://scenespine.cn)
- 邮箱：`contact@scenespine.cn`
