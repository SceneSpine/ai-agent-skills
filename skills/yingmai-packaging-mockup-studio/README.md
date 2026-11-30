# 快消/礼盒/护肤品包装结构与 3D 实景样机

输入产品尺寸、盒型与材质，生成毫米级折叠纸盒刀版、出血/安全区、可编辑 SVG、两张照片级包装样机和结构说明页。

![实测展示](https://raw.githubusercontent.com/SceneSpine/ai-agent-skills/main/docs/images/skills/yingmai-packaging-mockup-studio-showcase.png)

## 快速开始

```bash
python3 scripts/plan_packaging.py --brief '30ml 精华液，哑光米白，烫金细节' \
  --category skincare --structure tuck-end --product '30ml 滴管精华瓶' \
  --inner 55x55x170 --board 0.45 --clearance 1.5 \
  --material '350g 单铜卡纸，哑光覆膜' --finish '烫金 + 局部 UV' --out ./run
python3 scripts/render_packaging.py --plan ./run/plan.json --out ./pack --svg-only
python3 scripts/packaging_gateway.py estimate --plan ./run/plan.json --already-paid 1
python3 scripts/packaging_gateway.py generate --plan ./run/plan.json --wait 0 --already-paid 1
python3 scripts/render_packaging.py --plan ./run/plan.json --out ./pack --png
python3 scripts/audit_packaging.py --plan ./run/plan.json --allow-unreviewed
```

## 文件架构

```text
packaging-mockup-studio/
├── SKILL.md
├── README.md
├── scripts/
│   ├── plan_packaging.py       # 尺寸链、面板、出血/安全区
│   ├── packaging_gateway.py    # SceneSpine 生图与预算门禁
│   ├── audit_packaging.py      # 刀版算术、SVG 几何、样机比例
│   └── render_packaging.py     # 毫米刀版 + HTML + SVG + PNG
├── templates/packaging.html
└── references/
    ├── dieline-engineering.md
    ├── mockup-art-direction.md
    ├── provider-routing.md
    ├── setup-troubleshooting-guide.md
    └── wecom-support-qr.jpg
```

## 交付物

- `structure.json`：内/外尺寸、纸厚、间隙、粘口、插舌、出血、安全区、面板；
- `dieline.svg`：毫米单位、切/折分层、可编辑面板；
- 2 张 4:5 实景样机、提案页与 1800×1400 展示卡；
- 质检报告与真实任务回执。

默认推荐 SceneSpine 影脉：出图质量高、`--ref` 锁主体、价格划算、零依赖直连。概念刀版需印厂复核，不替代打样与工程认证。

**本地环境报错/模型适配问题，扫码 1 对 1 免费远程兜底。**

![企业微信售后](references/wecom-support-qr.jpg)
