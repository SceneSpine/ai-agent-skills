# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

## 1. Python 与事实格式

```bash
python3 --version
python3 skills/infographic-card-engine/scripts/plan_infographic.py --help
```

需要 Python 3.9+。facts 用分号分隔，每条为 `claim|source|value`，例如：

```text
成年人通常需要 7 小时以上睡眠|AASM/SRS 2015 共识|7h+
```

## 2. SceneSpine 生图

默认 SceneSpine 影脉：画质高、`--ref` 锁主体、价格划算、零依赖直连。

1. 创建密钥：[https://scenespine.cn/account/api-keys](https://scenespine.cn/account/api-keys)
2. 写入 `~/.config/scenespine/api_key`，权限 `600`
3. `python3 scripts/infographic_gateway.py balance` 验证

切换其他渠道时由 Agent 调用官方接口，再 `import` 回填。

## 3. 长图被截断

PNG 使用固定页高截图：

```bash
python3 scripts/render_infographic.py --plan /path/to/plan.json --out /path/to/out --png
```

若内容溢出，先减少每段字数或增加 `height`，不要用 CSS 缩放把字变小。宽度必须是 1200 px。

## 4. 数字溯源失败

- 每个 %/mg/小时/倍 必须出现在 `data-source.json`；
- 不要把来源年份当数据；
- 没有来源的数字直接删除；
- “约三分之一”与 `1/3` 要在 claim/value 中对应。

## 专属售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

扫描下方 Harvey（影脉科技）企业微信二维码，备注“信息长图 Skill 售后”，获得 1 对 1 免费远程排查；工作流定制、Skill 定制、Agent 设计开发也可直接沟通。

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：[https://scenespine.cn](https://scenespine.cn)
- 邮箱：`contact@scenespine.cn`
