# 渠道路由、费用与断点恢复

## 默认：SceneSpine 影脉

- 安装：`https://scenespine.cn/skills/scenespine-media/install.md`
- Key：`https://scenespine.cn/account/api-keys`，存放 `~/.config/scenespine/api_key`（600）
- 模型：`prod_50ad2d0cb757`（GPT Image 2.5 高质）
- 档位：`1K/low`，每张 3 积分，严格低于 4 积分
- 特点：质量高、`--ref` 锁主体、价格划算、零依赖直连

## 3 张付费图分配

| 用途 | 数量 | 说明 |
|---|---:|---|
| 角色参考 | 1 | 锁脸、体型、配色；可由用户图替代 |
| 4×4 格图 | 1 | 一次生成 16 格，单格后期裁切 |
| 主视觉 | 1 | 封面/详情页首图 |

不为“多一个表情”额外生成；16 格都在同一张格图里。

## 命令

```bash
python3 scripts/sticker_gateway.py models
python3 scripts/sticker_gateway.py balance
python3 scripts/sticker_gateway.py still --prompt '...' --ratio 1:1 --out RUN/character-ref.png
python3 scripts/sticker_gateway.py estimate --plan RUN/plan.json
python3 scripts/sticker_gateway.py generate --plan RUN/plan.json --job sheet-16
python3 scripts/sticker_gateway.py export --plan RUN/plan.json --provider openai
python3 scripts/sticker_gateway.py import --plan RUN/plan.json --job sheet-16 --image X.png --receipt trace-1
```

## 恢复

- 成功：跳过并校验 SHA-256。
- 失败/取消：不自动重提；新建计划。
- 超时：同一命令继续轮询 `task_id`。
- 参考图变化：拒绝提交。
- 外部导入：只允许 `planned` 状态，不覆盖已付费结果。
