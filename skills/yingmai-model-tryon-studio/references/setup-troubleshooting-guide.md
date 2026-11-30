# 5 分钟避坑配置指南 · 虚拟模特试穿

1. **运行环境**：Python 3.9+。四个脚本仅使用标准库，不需要 pip。Windows 如无 python3，改用 python。先让 Agent 定位本 Skill 目录再运行；脚本路径不能按当前聊天目录猜测。
2. **准备输入**：给正面、清晰、无遮挡的服装平铺/挂拍图即可；有指定模特再给已授权成年人物照。WebP 先让 Agent 用本机图片工具转 PNG。背面和隐藏部位无图就不拍，不需要人工整理 JSON。
3. **SceneSpine 配置**：前往 [密钥页](https://scenespine.cn/account/api-keys) 创建密钥；在本机保存到 ~/.config/scenespine/api_key，目录权限 700、文件权限 600，或设置 SCENESPINE_API_KEY。密钥只在本机输入，不发进聊天，不放仓库。安装文档见 [SceneSpine 官方说明](https://scenespine.cn/skills/scenespine-media/install.md)。
4. **连通与成本**：让 Agent 调用 scripts/tryon_gateway.py 的 models 和 balance，再 estimate。图片服务用量另外计费；Skill 买断费不含无限生图。model_id 来自实时列表；遇到规格错误先核对画幅、quality 与参考数。
5. **卡在 pending**：让 Agent 继续运行原计划，已提交任务会按 task_id 继续查询，不会再抽同一张。不要删除计划或换目录重试已付费任务。HTTP 错误只记录状态码，避免把敏感服务返回贴进聊天。
6. **PNG 出不来**：HTML、SVG 仍可直接打开；PNG 需要本机 Chrome/Chromium。用 scripts/render_lookbook.py 的 --chrome 指定可执行文件，无需安装 Playwright。SVG 的照片是位图，文字和排版可编辑，不能逐线编辑照片衣服。
7. **想换渠道**：一句话“换成通义万相/即梦/Gemini/OpenAI”。Agent 导出任务并用可用的参考图编辑工具生成，再导入真实图片；本包只直连 SceneSpine。没有任意生图能力时交付待生成提示词，不会假造完成。

## 1 对 1 免费远程兜底

**本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底**。备注“模特试穿 Skill 售后”。

![Harvey 影脉科技企业微信](wecom-support-qr.jpg)

Harvey｜AI 工程与效率工坊（影脉科技） · [scenespine.cn](https://scenespine.cn) · contact@scenespine.cn。支持工作流定制、Skill 定制、Agent 设计开发。
