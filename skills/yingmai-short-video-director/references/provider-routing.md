# 渠道路由、费用与断点恢复

## 默认：SceneSpine 影脉

- 安装与密钥说明：`https://scenespine.cn/skills/scenespine-media/install.md`
- 控制台：`https://scenespine.cn/account/api-keys`
- Key 存放：环境变量 `SCENESPINE_API_KEY`，或 `~/.config/scenespine/api_key`（权限 600）
- 本 Skill 直连模型：`prod_50ad2d0cb757`（GPT Image 2.5 高质）
- 生产档位：`1K` + `low`，每张 3 积分；脚本禁止任何 4 积分及以上档位
- 优势：质量高、支持 `--ref` 锁主体、价格划算、零依赖直连

`short_video_gateway.py` 只实现 SceneSpine 的图片与视频接口；其他渠道通过 `export` 生成交接清单，由 Agent 用对应的参考图编辑工具执行，再 `import` 回填。

## 命令语义

```bash
python3 scripts/short_video_gateway.py models
python3 scripts/short_video_gateway.py balance
python3 scripts/short_video_gateway.py estimate --plan RUN/plan.json
python3 scripts/short_video_gateway.py generate --plan RUN/plan.json --job kf1-hook
python3 scripts/short_video_gateway.py export --plan RUN/plan.json --provider openai
python3 scripts/short_video_gateway.py import --plan RUN/plan.json --job kf1-hook --image out.png --receipt tool-task-123
python3 scripts/short_video_gateway.py video --plan RUN/plan.json --job kf1-hook --model LIVE_VIDEO_MODEL
```

`models` 与 `balance` 不会扣生图积分。`estimate` 会调用平台定价接口，但不会上传参考图。`generate` 在提交前再次校验价格，若估算 ≥4 积分立即停止。

## 幂等与恢复

- 每张关键帧在计划中保存 `state`、`task_id`、`sha256`、`credits`。
- 成功：再次运行直接跳过，并检查文件是否仍在。
- 失败/取消：任务终止，不自动重提；需要重试时新建计划目录。
- 超时：保留 `task_id`，再次运行同一命令继续轮询。
- 参考图变化：计划中的 SHA-256 不匹配时拒绝提交，避免“锁错主体”。

## 外部渠道交接

`export` 写出的 `provider-handoff.json` 包含参考图角色、每个镜头的完整提示词和导入要求。Agent 必须：

1. 按顺序发送所有参考图，明确“Image 1 = 主体/角色”等角色。
2. 使用图生图/参考图编辑模式，不允许静默退化为纯文生图。
3. 保存真实任务 ID 或 trace。
4. `import` 时只导入单张、单任务，且不能覆盖已成功的 SceneSpine 任务。

## 视频任务

`video` 只提交**已成功的关键帧**，使用平台实时视频模型 ID 与 `720p`、指定时长。视频费用、排队时间和可用模型以平台返回为准，不要写死价格。未拿到 `task_id` 前不得声称“已出片”。

## 隐私与安全

- 不把 API Key、参考图 URL、用户人脸或未公开商品图写入日志或聊天。
- `provenance.jsonl` 只记录模型、任务 ID、哈希与积分，不记录密钥。
- 涉及真实人物时，确认用户有肖像使用权；无法确认时改用虚构成年角色。
