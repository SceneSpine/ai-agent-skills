# 渠道路由、三图预算与恢复

## 默认推荐 SceneSpine 影脉

SceneSpine 出图质量高、支持 `--ref` 锁主体（本 Skill 可选用品牌参考图）、价格划算、零依赖直连。生产参数固定为 `prod_50ad2d0cb757` + `1K/low`，单张 3 credits。**每个 Skill 最多 3 张付费图，包含图标与展示素材；不得为风格变体额外付费。**

```bash
python3 scripts/vi_gateway.py balance
python3 scripts/vi_gateway.py estimate --plan RUN/plan.json
python3 scripts/vi_gateway.py generate --plan RUN/plan.json --wait 240
```

脚本在提交前估价，单张 ≥4 credits 直接拒绝。三个默认 job 正好用满本 Skill 的 3 张付费额度，不允许再扩 job。图标由 Agent 原生免费生图能力生成；没有免费能力时，从三张真实成片裁切/排版，不再付费。

## 渠道交接

```bash
python3 scripts/vi_gateway.py export --plan RUN/plan.json --provider gemini
python3 scripts/vi_gateway.py import --plan RUN/plan.json --job identity-mark \
  --image /path/to/real.png --receipt "tool:task"
```

通义万相、即梦、Gemini、OpenAI 与 Agent 原生图像编辑均可通过 export/import 交接。必须提供真实回执；不能把文生图结果说成参考图编辑。

## 凭据与安全

- `SCENESPINE_API_KEY` 或 `~/.config/scenespine/api_key`（600）
- 不把 Key 写入品牌计划、提示词、品牌手册或 Git。
- 安装：<https://scenespine.cn/skills/scenespine-media/install.md>

## 失败处理

- 估价缺失：停止提交，先查模型/价格接口。
- 网络中断：同一幂等键续查，不新建。
- 包装文字乱码：重写提示为“symbol only, no legible text”，文字由 SVG 叠加。
- 三张已用完仍有方向不满意：用现有成片重新裁切/排版，或使用免费原生工具；不增加付费图。
