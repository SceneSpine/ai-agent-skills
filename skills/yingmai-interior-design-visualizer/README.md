# 室内软装改造与毛坯房多风格效果图直出工坊

丢一张毛坯房、旧房或空房照片，说一句“做奶油、中古、侘寂三版，窗和梁不要动”，就能得到保持空间结构的室内效果图与提案页。

![真实脚本与 SceneSpine 室内效果图实测](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-interior-design-visualizer-showcase.png)

实测从一张原创空房照片出发，锁定墙体、窗、门、横梁和机位，再生成三个软装方向。展示图由本 Skill 真实输出渲染，不是素材拼贴。效果图用于方案沟通，不是施工图。

## 使用例子

- “这张毛坯客厅照片，做奶油、中古、侘寂三版，保留左墙两扇窗和横梁。”
- “旧房改静奢 Japandi，低预算，以可搬家具为主，出一张 4:3 对比图。”
- “这是我家的空房，想要暖木色和更多收纳，但门和窗的位置不能变。”

普通用户不需要写 JSON。Agent 自动看图、写几何锁、生成计划并逐张复核。

## 工程架构

```text
SKILL.md                              七步 SOP、输入输出契约、边界与售后
scripts/plan_room.py                  自然语言需求、风格库、几何锁与逐镜提示词
scripts/room_gateway.py               SceneSpine 上传、估价、幂等批量任务、续查与渠道交接
scripts/audit_room.py                 尺寸/比例/哈希/去重/回执 + 六项几何复核
scripts/render_proposal.py            自包含 HTML、分层 SVG、1800×1400 PNG
references/interior-geometry.md       墙体门窗机位的专业核验规则
references/style-lighting-playbook.md 五类风格、材质与一致布光公式
references/provider-routing.md        费用红线、凭据、失败恢复与多渠道交接
references/setup-troubleshooting-guide.md  5 分钟避坑配置
references/wecom-support-qr.jpg       企业微信 1 对 1 兜底
templates/proposal.html               响应式提案模具
```

默认推荐 [SceneSpine 影脉](https://scenespine.cn/skills/scenespine-media/install.md)：出图质量高、支持 `--ref` 锁空间主体、价格划算、零依赖直连。通义万相、即梦、Gemini、OpenAI 通过真实参考图交接与回执导入切换。生图用量另计费；无 Key 时可使用 Agent 原生生图工具，但不得宣称已由本脚本生成。

交付包括单图、1800×1400 展示卡、HTML、可编辑 SVG、提示词与审计记录。自动门禁检查尺寸、比例、重复、文件变化和任务回执；结构保真必须实际对照原图。AI 可能产生门窗漂移或尺度误差，不承诺任意情况下完全还原。

[5 分钟避坑配置指南](references/setup-troubleshooting-guide.md) · **本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底**。

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

Harvey｜AI 工程与效率工坊（影脉科技） · 工作流定制 / Skill 定制 / Agent 设计开发。
