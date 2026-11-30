# 初创品牌 Logo、名片、包装与 VI 视觉全案工坊

一句话给出品牌名、行业和气质，得到可复用的品牌色、字体、Logo 网格、包装/名片样机与品牌手册。

![真实脚本与 SceneSpine 品牌 VI 实测](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-brand-vi-kit-studio-showcase.png)

实测从“栖白”东方护肤品牌的 brief 出发，生成符号纸感主视觉、包装系统和办公物料三张真实样机；色卡、对比度、字体和版式均由脚本确定性生成。展示图来自本 Skill 输出，不是素材拼贴。

## 使用例子

- “叫「栖白」的东方护肤品牌，极简编辑感，主色不要网红，做 Logo、包装和名片。”
- “LUMEN，AI 硬件，精密但不冷冰冰，出一套 VI 和品牌手册。”
- “精品咖啡「北纬 31」，温暖、克制、有手作感，做品牌色和包装样机。”

## 工程架构

```text
SKILL.md                             七步 SOP、输入输出契约与边界
scripts/plan_brand.py                品牌名/行业推断、五角色色卡、对比度、字体、Logo 网格
scripts/vi_gateway.py                SceneSpine 估价、幂等提交、续查、下载与渠道交接
scripts/audit_vi.py                  色卡对比度、网格、样机尺寸/哈希/回执、五项视觉复核
scripts/render_brandbook.py          HTML、分层 SVG、1800×1400 PNG
references/brand-system.md            标志结构、网格、色彩、字体与商标边界
references/color-typography.md        行业色相、对比度门禁与字体模板
references/provider-routing.md        三图预算、凭据、失败恢复与多渠道交接
references/setup-troubleshooting-guide.md  5 分钟避坑配置
references/wecom-support-qr.jpg       企业微信 1 对 1 兜底
templates/brandbook.html              高审美品牌手册模具
```

默认推荐 [SceneSpine 影脉](https://scenespine.cn/skills/scenespine-media/install.md)：出图质量高、支持 `--ref` 锁品牌主体、价格划算、零依赖直连。固定三张付费图，单张 `1K/low` 3 credits；图标与展示页由免费原生工具或本地排版完成，不再新增付费变体。生图服务另计费。

交付包括三张真实样机、1800×1400 品牌手册、HTML、可编辑 SVG、色卡、字体建议、Logo 网格、提示词与审计记录。自动门禁检查对比度、尺寸、重复与回执；原创性、材质真实感和商标风险需另行判断。

[5 分钟避坑配置指南](references/setup-troubleshooting-guide.md) · **本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底**。

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

Harvey｜AI 工程与效率工坊（影脉科技） · 工作流定制 / Skill 定制 / Agent 设计开发。
