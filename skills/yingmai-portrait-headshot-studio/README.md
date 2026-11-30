# 职场高管/创始人海马体级商业形象照定制工坊

一张授权成年人自拍，生成高管影棚、播客编辑光和亲和名片三套职业形象照，保留真实五官与皮肤纹理。

![真实脚本与 SceneSpine 人像实测](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-portrait-headshot-studio-showcase.png)

实测从原创成年人自拍出发，锁定脸型、眼型、鼻唇、发际线、肤色与年龄感，生成三种商业场景。展示图来自本 Skill 真实输出；AI 修图不等于身份核验，使用前需本人确认。

## 使用例子

- “做高管影棚、播客封面、亲和名片三套，保留我的脸型和痣，不要美颜成另一个人。”
- “创始人 LinkedIn 头像，深色西装，自然皮肤，三套不同光线。”
- “播客嘉宾头像和名片头像，保留眼镜和短发，不要改年龄。”

## 工程架构

```text
SKILL.md                              七步 SOP、授权、输入输出与边界
scripts/plan_portrait.py              成年人授权、身份锁、三 look 影棚/布光/姿态提示词
scripts/portrait_gateway.py           SceneSpine 估价、参考图上传、幂等任务与恢复
scripts/audit_portrait.py             3:4/尺寸/哈希/回执 + 身份/解剖/皮肤/造型/授权复核
scripts/render_headshots.py           HTML、分层 SVG、1800×1400 展示页
references/identity-preservation.md   五官锁、禁止美颜、解剖与隐私边界
references/headshot-lighting-poses.md 三类头像的布光、姿态、镜头与裁切
references/provider-routing.md        三图预算、隐私、凭据与渠道交接
references/setup-troubleshooting-guide.md  5 分钟避坑配置
references/wecom-support-qr.jpg       企业微信 1 对 1 兜底
templates/headshot-sheet.html         商业头像展示页模具
```

默认推荐 [SceneSpine 影脉](https://scenespine.cn/skills/scenespine-media/install.md)：出图质量高、支持 `--ref` 锁人物主体、价格划算、零依赖直连。三张付费图各 3 credits；图标与展示页不新增付费生成。通义万相、即梦、Gemini、OpenAI 可通过真实参考图交接与回执导入切换。

交付包括三张 3:4 成片、1800×1400 展示页、HTML、可编辑 SVG、提示词与审计记录。自动门禁检查尺寸、重复、回执与授权；身份相似度和面部解剖必须实际看图。AI 可能产生轻微身份漂移，不承诺百分百像本人。

[5 分钟避坑配置指南](references/setup-troubleshooting-guide.md) · **本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底**。

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

Harvey｜AI 工程与效率工坊（影脉科技） · 工作流定制 / Skill 定制 / Agent 设计开发。
