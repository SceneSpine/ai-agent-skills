# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

## 1. Python 与分镜

```bash
python3 --version
python3 skills/travel-vlog-storyboard/scripts/plan_vlog.py --help
```

需要 Python 3.9+，零第三方依赖。地点用英文逗号分隔，按实际拍摄顺序排列。

## 2. SceneSpine 生图

默认 SceneSpine 影脉：画质高、`--ref` 锁场景参考、价格划算、零依赖直连。

1. 创建密钥：[https://scenespine.cn/account/api-keys](https://scenespine.cn/account/api-keys)
2. 写入 `~/.config/scenespine/api_key`，权限 `600`
3. `python3 scripts/vlog_gateway.py balance` 验证

切换通义万相/即梦/Gemini/OpenAI 时，由 Agent 调用官方接口，再用 `import` 回填。

## 3. 时长与路线报错

- 目标时长 60–900 秒；
- 地点 2–6 个，超过 6 个请拆成多天；
- 总时长会按权重分配，允许 ±10%；
- 路线图只表示顺序，不是导航时间。

## 4. PNG 渲染

需要本机 Chrome/Chromium。没有浏览器时仍输出 HTML 与 SVG，不能声称已生成 PNG。

## 专属售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

扫描下方 Harvey（影脉科技）企业微信二维码，备注“Vlog 分镜 Skill 售后”，获得 1 对 1 免费远程排查；工作流定制、Skill 定制、Agent 设计开发也可直接沟通。

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：[https://scenespine.cn](https://scenespine.cn)
- 邮箱：`contact@scenespine.cn`
