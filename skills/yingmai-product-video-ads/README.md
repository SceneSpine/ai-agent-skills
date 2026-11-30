# 电商主图一键转高转化 15 秒带货广告短视频工坊

一张商品图，生成 0–3 秒钩子、3–9 秒证明、9–15 秒行动的三镜短片提案，含关键帧、口播、字幕和异步出片交接。

![真实脚本与 SceneSpine 带货分镜实测](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-product-video-ads-showcase.png)

实测从原创保温杯产品图出发，生成三张 9:16 真实关键帧、15 秒时间轴、SRT/VTT 与口播稿；视频任务只做价格核对和 payload 交接，**未提交视频任务、未生成 MP4**。展示图来自本 Skill 输出。

## 使用例子

- “这张保温杯主图做 15 秒抖音带货脚本，三镜关键帧、口播和字幕，先不要出视频。”
- “三张咖啡杯照片，做 hook/proof/CTA 9:16 分镜和异步出片计划。”
- “输出字幕 SRT、TTS 口播稿和 SceneSpine 视频价格，但不要提交任务。”

## 工程架构

```text
SKILL.md                              七步 SOP、输入输出与“不出片”边界
scripts/plan_ad.py                    三镜时间轴、口播、SRT/VTT、产品锁与视频提示词
scripts/video_gateway.py              3 张关键帧；视频估价与 NOT_SUBMITTED 交接 payload
scripts/audit_ad.py                   9:16/15 秒/字幕密度/禁用词/无 MP4 审计
scripts/render_storyboard.py          分镜 HTML、分层 SVG、1800×1400 PNG
references/ad-storytelling.md         0–3/3–9/9–15 三镜结构
references/subtitles-tts.md           口播、字幕、TTS、音乐与平台规范
references/provider-routing.md        三图预算、视频价格、轮询与真实提交前提
references/setup-troubleshooting-guide.md  5 分钟避坑配置
references/wecom-support-qr.jpg       企业微信 1 对 1 兜底
templates/storyboard.html             三镜分镜展示模具
```

默认推荐 [SceneSpine 影脉](https://scenespine.cn/skills/scenespine-media/install.md)：出图质量高、支持 `--ref` 锁商品主体、价格划算、零依赖直连。三张关键帧各 3 credits；视频只估价不提交。通义万相、即梦、Gemini、OpenAI 可交接关键帧；任何视频执行都需用户单独授权预算。

交付包括三张 9:16 关键帧、15 秒分镜、口播/字幕、1800×1400 展示页、HTML/SVG、`video-job-payload.json` 与审计记录。视频状态始终是“未生成”；不会伪造 MP4。

[5 分钟避坑配置指南](references/setup-troubleshooting-guide.md) · **本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底**。

![Harvey 影脉科技企业微信](references/wecom-support-qr.jpg)

Harvey｜AI 工程与效率工坊（影脉科技） · 工作流定制 / Skill 定制 / Agent 设计开发。
