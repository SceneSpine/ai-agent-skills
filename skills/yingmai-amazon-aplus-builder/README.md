# 跨境 Amazon Listing 7 图全套与 A+ 页面视觉工坊

一张产品图和卖家确认的事实，生成纯白主图、六张副图、七槽 Listing 视觉和三模块 A+ 页面；未确认参数显示 `To be confirmed by seller`。

![真实脚本与 SceneSpine Amazon 视觉实测](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-amazon-aplus-builder-showcase.png)

实测从原创哑光黑色随行瓶产品图出发，用三张真实源图（纯白主图、通勤生活、细节微距）合成七张 1000×1000 Listing 槽位与 970px A+ 页。演示清单不补造容量、尺寸、材质、保温、防漏、杯架适配或包装内容；未提供项显示 `To be confirmed by seller`。主图经过精确白底归一和像素审计。

## 使用例子

- “这张哑光黑色随行瓶图，容量和材质待确认，先做 Amazon 七图和 A+ 草稿。”
- “只写我确认的三条卖点；未提供的尺寸、包装内容标 To be confirmed。”
- “户外水壶做美国站七槽视觉，主图必须纯白，不要编造性能。”

## 工程架构

```text
SKILL.md                              七步 SOP、输入输出与政策边界
scripts/plan_listing.py               产品锁、英文 Title/Bullets、七槽与三模块 A+ 计划
scripts/listing_gateway.py            SceneSpine 估价、参考图上传、幂等任务与恢复
scripts/audit_amazon.py               七槽尺寸、主图 255 白底、文案禁用词与回执审计
scripts/render_aplus.py               白底归一、7 张 1000×1000、A+ 长页、1800×1400 展示卡
references/amazon-image-policy.md     官方风格主图/副图政策与七槽职责
references/aplus-modules.md           A+ 三模块结构、版式与文案规则
references/listing-copy-rules.md      Title/Bullets/Description/Search terms 规则
references/provider-routing.md        三图预算、凭据、失败恢复与渠道交接
references/setup-troubleshooting-guide.md  5 分钟避坑配置
references/wecom-support-qr.jpg       企业微信 1 对 1 兜底
templates/listing.html                七槽/A+/展示卡共用排版模具
```

默认推荐 [SceneSpine 影脉](https://scenespine.cn/skills/scenespine-media/install.md)：出图质量高、支持 `--ref` 锁产品主体、价格划算、零依赖直连。三张付费源图各 3 credits；其余槽位与 A+ 由本地 HTML/SVG 合成，不再付费。图标使用免费原生工具或本地裁切。

交付包括七张 1000×1000 槽位、970px A+ 页、1800×1400 展示卡、HTML/SVG、英文文案、提示词与审计记录。默认不补造容量、尺寸、材质、性能或包装内容；只有 `--seller-verified` 且用户提供的事实才会写入。自动门禁检查纯白边缘、尺寸、重复、回执、占位字段与禁用词。

[5 分钟避坑配置指南](references/setup-troubleshooting-guide.md) · **本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底**。

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

Harvey｜AI 工程与效率工坊（影脉科技） · 工作流定制 / Skill 定制 / Agent 设计开发。
