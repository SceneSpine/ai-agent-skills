# 渠道路由、费用与断点恢复

## 默认：SceneSpine 影脉

- 安装说明：`https://scenespine.cn/skills/scenespine-media/install.md`
- Key：`https://scenespine.cn/account/api-keys`，存放 `~/.config/scenespine/api_key`（600）
- 模型：`prod_50ad2d0cb757`（GPT Image 2.5 高质）
- 档位：`1K` + `low`，每张 3 积分，严格低于 4 积分
- 特点：质量高、`--ref` 锁主体、价格划算、零依赖直连

## 角色一致性流程

1. `still` 生成角色定妆图（也计入 3 张付费图预算）。
2. `plan_comic_drama.py --character-ref` 把定妆图写入计划并记录 SHA-256。
3. `generate` 上传角色图作为参考，所有镜头共用同一参考。
4. 逐图复核脸、发型、服装、体态；不通过只重做单镜。

3 张付费图预算下，建议分配：1 张角色定妆 + 2 张代表镜头，或 3 张代表镜头（复用已有角色图）。不要为“多一个角度”额外付费。

## 命令

```bash
python3 scripts/comic_gateway.py models
python3 scripts/comic_gateway.py balance
python3 scripts/comic_gateway.py still --prompt '...' --ratio 3:4 --out RUN/character-sheet.png
python3 scripts/comic_gateway.py estimate --plan RUN/plan.json
python3 scripts/comic_gateway.py generate --plan RUN/plan.json --job panel-01
python3 scripts/comic_gateway.py export --plan RUN/plan.json --provider gemini
python3 scripts/comic_gateway.py import --plan RUN/plan.json --job panel-01 --image X.png --receipt trace-1
python3 scripts/comic_gateway.py video --plan RUN/plan.json --job panel-01 --model LIVE_VIDEO_MODEL
```

## 恢复规则

- 成功任务：跳过并校验文件 SHA-256。
- 失败/取消：不自动重提；新建计划重试。
- 超时：保留 `task_id`，重复同一命令只恢复轮询。
- 参考图变化：拒绝提交，避免角色锁错。
- 外部导入：只能导入 `planned` 状态的任务，不能覆盖已付费结果。

## 视频

`video` 只提交已成功的关键帧，使用平台实时视频模型与 `720p`。未返回 `task_id` 前不得声称已出片。视频费用不包含在图片预算内，也不属于本次 3 张图片额度。
