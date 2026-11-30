# 服装鞋包 AI 虚拟模特换装与本地化棚拍工坊

丢一张商品图，说“这件西装做欧美、日韩、国风三套模特上身电商图”，由 Agent 提取款式特征、调用参考图生成、逐张核对并交付可用套图。

![真实脚本与 SceneSpine 参考图生成实测](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-model-tryon-studio-showcase.png)

当前实测使用原创 AI 奶油白西装参考图，分别生成三个市场的成年虚构模特棚拍；实际出图与任务回执经本 Skill 脚本留存。不是实物摄影，不是尺码模拟。实测范围是服装正面三市场；鞋、包、固定真人与背拍有专用路线，交付仍需各自看图核验。

## 使用例子

- “这张平铺西装，做欧美、日韩、国风三个成年女模特正面棚拍，别改纽扣和口袋。”
- “用我这张有授权的成年模特照试穿这件外套，保持同一人，出正面和细节图。”
- “这个包做日韩成年模特手提图，不要加肩带，交付 3:4 原图和可编辑排版。”

Agent 自动处理命令、特征锁和任务目录，普通用户不需要制作 CSV/JSON。仅有文字时可创作概念款，但不得宣传为参考图试穿。

## 四层工程与交付

```text
SKILL.md                                  七步执行 SOP、路由与交付边界
scripts/plan_tryon.py                      自然语言需求与图像角色、商品结构锁、镜头计划
scripts/tryon_gateway.py                   SceneSpine 参考图上传、估价、幂等任务、渠道交接导入
scripts/audit_tryon.py                     栅格完整性、尺寸比例、去重、来源和逐图复核记录
scripts/render_lookbook.py                 自包含 HTML、分层 SVG、本机 Chrome PNG
references/garment-fidelity.md             服装/鞋/包与人物的具体核验规则
references/provider-routing.md             渠道适配、凭据、失败与恢复契约
references/setup-troubleshooting-guide.md  5 分钟配置与售后
references/wecom-support-qr.jpg            企业微信
templates/lookbook.html                   商业时装展示页模具
```

交付单图、1800×1400 高清展示卡、自包含 HTML、分层 SVG、提示词与质检记录。SVG 文字、排版与照片图层可编辑，照片内容仍是位图。PNG 依赖已安装的 Chrome/Chromium；其他脚本零第三方依赖，要求 Python 3.9+。

默认推荐 [SceneSpine 影脉](https://scenespine.cn/skills/scenespine-media/install.md)：出图/出片质量高、支持 `--ref` 锁主体、价格划算、零依赖直连。脚本原生接入 SceneSpine；通义万相、即梦、Gemini、OpenAI 通过 Agent 参考图工具交接与真实回执导入切换。用户需具备相应渠道；图片生成用量另外计费。无 Key 可使用 Agent 原生参考图编辑能力；无生图工具时只交付待生成计划。

技术门禁可检测尺寸、图片重复、文件变化和回执，款式、人体与身份需逐张实际看图。参考生成可能产生结构误差，不承诺任意细节完全复刻；不提供尺码或真实合身度预测。

## 安装与售后

从公开总仓库 [SceneSpine/ai-agent-skills](https://github.com/SceneSpine/ai-agent-skills) 获取该技能目录，放入 Agent 的 skills 目录，再用上面的自然语言例句调用。兼容 Claude Code、Cursor、Codex、Antigravity、OpenClaw 与 WorkBuddy 的 Skill 工作流；生图工具可用性随环境而异。

[5 分钟避坑配置指南](references/setup-troubleshooting-guide.md) · **本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底**。

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

Harvey｜AI 工程与效率工坊（影脉科技） · 工作流定制 / Skill 定制 / Agent 设计开发。
