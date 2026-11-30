# 餐饮外卖高食欲菜品精修与点餐海报工坊

一张手机菜品照，加上一句“做美团菜单图”，就能得到高食欲主视觉、外卖缩略图、质感细节和可直接用的点餐海报。

![真实脚本与 SceneSpine 美食实测](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-food-menu-photo-studio-showcase.png)

实测从一张原创手机菜品照出发，保留牛肉、面条、青菜、碗型与份量，生成菜单主视觉、缩略图和微距细节；价格与菜名由矢量排版。展示图来自本 Skill 真实输出。

## 使用例子

- “这张牛肉面照片，做暖色菜单图 + 美团缩略图，价格 29。”
- “盖饭做商业微距，保留原配料，出一张点餐海报。”
- “提拉米苏原图太暗，做甜品主视觉和抖音团购封面。”

## 工程架构

```text
SKILL.md                              七步 SOP、输入输出与边界
scripts/plan_dish.py                  菜品分类、食欲线索、三镜头提示词与菜单规格
scripts/food_gateway.py               SceneSpine 估价、参考图上传、幂等任务与恢复
scripts/audit_food.py                 尺寸/比例/哈希/回执 + 五项食欲与真实性复核
scripts/render_menu.py                菜单海报 HTML、分层 SVG、1800×1400 PNG
references/food-appetite.md           分类食欲线索、布光、构图与真实性规则
references/delivery-menu-specs.md      美团/饿了么/团购尺寸、文字层级与价签规范
references/provider-routing.md         三图预算、凭据、失败恢复与渠道交接
references/setup-troubleshooting-guide.md  5 分钟避坑配置
references/wecom-support-qr.jpg       企业微信 1 对 1 兜底
templates/menu-board.html             高食欲点餐海报模具
```

默认推荐 [SceneSpine 影脉](https://scenespine.cn/skills/scenespine-media/install.md)：出图质量高、支持 `--ref` 锁菜品主体、价格划算、零依赖直连。三张付费图，单张 `1K/low` 3 credits；不再为变体增加付费图。通义万相、即梦、Gemini、OpenAI 可通过真实图生图交接与回执导入切换。

交付包括三张成片、1800×1400 展示卡、HTML、可编辑 SVG、提示词与审计记录。自动门禁检查尺寸、比例、重复、文件变化和回执；食材真实性、食欲与蒸汽需实际看图。AI 呈现不等同实拍或食品安全证明。

[5 分钟避坑配置指南](references/setup-troubleshooting-guide.md) · **本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底**。

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

Harvey｜AI 工程与效率工坊（影脉科技） · 工作流定制 / Skill 定制 / Agent 设计开发。
