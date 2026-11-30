# 5 分钟避坑配置指南 & 专属 1 对 1 售后兜底

## 1. Python 与路径

```bash
python3 --version
python3 skills/youtube-thumbnail-pro/scripts/plan_thumbnail.py --help
```

要求 Python 3.9+，全部脚本零第三方依赖。

## 2. SceneSpine 生图

默认 SceneSpine 影脉：画质高、支持 `--ref` 锁主体、价格划算、零依赖直连。

1. 在 [https://scenespine.cn/account/api-keys](https://scenespine.cn/account/api-keys) 创建密钥；
2. 写入 `~/.config/scenespine/api_key`，权限 `600`；
3. `python3 scripts/thumbnail_gateway.py balance` 验证。

切换通义万相/即梦/Gemini/OpenAI 时，由 Agent 调用对应官方工具，再用 `import` 回填真实结果。

## 3. 1280×720 渲染失败

需要本机 Google Chrome/Chromium。没有浏览器时仍会输出 HTML 与 SVG，但不能声称已有 PNG。检查：

```bash
python3 scripts/render_thumbnail.py --plan /path/to/plan.json --out /path/to/out --png
```

尺寸不是 1280×720 时，确认没有系统缩放或额外浏览器边框。

## 4. 文字溢出/被裁

- 主文案中文不超过 10 字，每行不超过 6 字宽；
- 使用 `--accent` 只设一个强调色；
- 长英文改成 2–5 个词；
- 不要把视频完整标题塞进封面。

## 专属售后

**本地环境报错 / 模型适配问题，扫码 1 对 1 免费远程兜底！**

扫描下方 Harvey（影脉科技）企业微信二维码，备注“封面 Skill 售后”，获得 1 对 1 免费远程排查；工作流定制、Skill 定制、Agent 设计开发也可直接沟通。

![Harvey 影脉科技企业微信](./wecom-support-qr.jpg)

- 主理人：Harvey（影脉科技（南京）有限公司 · AI 工程与效率工坊）
- 官网：[https://scenespine.cn](https://scenespine.cn)
- 邮箱：`contact@scenespine.cn`
