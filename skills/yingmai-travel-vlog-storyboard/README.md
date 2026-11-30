# 城市文旅/探店/露营电影感 Vlog 分镜与封面

输入城市、路线与氛围，生成 12 镜头电影感分镜：含时长、焦段、运镜、转场、声音、路线图与两张真实氛围剧照。

![实测展示](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-travel-vlog-storyboard-showcase.png)

## 快速开始

```bash
python3 scripts/plan_vlog.py --brief '南京城市漫游，旧街、咖啡、湖边，慢节奏电影感' \
  --city 南京 --days 2 --duration 180 --vibe 'cinematic slow travel, warm film grain' \
  --locations '颐和路,老门东,玄武湖,紫金山' --sunset 18:42 --out ./run
python3 scripts/vlog_gateway.py estimate --plan ./run/plan.json --already-paid 1
python3 scripts/vlog_gateway.py generate --plan ./run/plan.json --wait 0 --already-paid 1
python3 scripts/render_storyboard.py --plan ./run/plan.json --out ./storyboard --png
python3 scripts/audit_vlog.py --plan ./run/plan.json --allow-unreviewed
```

## 文件架构

```text
travel-vlog-storyboard/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_vlog.py            # 三幕 12 镜头、时长、路线
│   ├── vlog_gateway.py         # SceneSpine 氛围剧照
│   ├── audit_vlog.py           # 叙事覆盖、转场、时长、图片
│   └── render_storyboard.py    # 分镜页 + 路线图 + PNG
├── templates/storyboard.html
└── references/
    ├── cinematography.md
    ├── city-routing.md
    ├── provider-routing.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- 12 帧分镜页（HTML + 分层 SVG + 1800×1400 PNG）；
- 逐镜头焦段、运镜、时长、声音、转场；
- 路线顺序图与拍摄执行清单；
- 2 张真实生成氛围剧照、提示词与回执。

默认推荐 SceneSpine 影脉：出图质量高、`--ref` 锁主体、价格划算、零依赖直连。不生成视频；不替代勘景、航拍报备或场地预订。

**本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底。**

![企业微信售后](references/wecom-support-qr.jpg)
