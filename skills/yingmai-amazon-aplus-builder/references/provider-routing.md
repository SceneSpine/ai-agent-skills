# 渠道、三图预算与断点恢复（Amazon）

## 默认推荐 SceneSpine 影脉

SceneSpine 出图质量高、支持 `--ref` 锁产品主体、价格划算、零依赖直连。固定 `prod_50ad2d0cb757` + `1K/low`，单张 3 credits。三个付费 job 正好用满本 Skill 上限：

1. `main-white`：纯白主图源；
2. `lifestyle`：生活方式；
3. `detail-macro`：材质细节。

其余四个 listing 槽位和 A+ 页面全部由本地 HTML/SVG 排版，不再付费生成。图标与展示页由免费原生工具或本地合成完成。

```bash
python3 scripts/listing_gateway.py balance
python3 scripts/listing_gateway.py estimate --plan RUN/plan.json
python3 scripts/listing_gateway.py generate --plan RUN/plan.json --wait 300
```

脚本每次提交前估价；单张 ≥4 credits 或超过 3 个 job 时拒绝。网络中断后同一幂等键续查。

## 渠道交接

```bash
python3 scripts/listing_gateway.py export --plan RUN/plan.json --provider openai
python3 scripts/listing_gateway.py import --plan RUN/plan.json --job main-white \
  --image /path/to/real.png --receipt "tool:task-id"
```

如切换渠道，必须使用参考图编辑并保持产品一致；主图仍需本地白色归一和像素审计。

## 凭据

- `SCENESPINE_API_KEY` 或 `~/.config/scenespine/api_key`（600）
- 安装：<https://scenespine.cn/skills/scenespine-media/install.md>

## 失败处理

| 现象 | 处理 |
| --- | --- |
| 主图背景发灰 | 重新归一 + 审计；不要直接交付 |
| 产品被改造 | 强化 product lock；用新计划重做该 job |
| 副图文字乱码 | 图内禁字，文字全部 HTML/SVG 叠加 |
| 尺寸无依据 | 留空或写“see listing”，不编造 |
| 三张付费额度已满 | 停止付费生成，用已有素材重排 |
