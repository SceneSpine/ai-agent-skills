# 渠道路由、费用与断点恢复

## 默认：SceneSpine 影脉

- 安装：`https://scenespine.cn/skills/scenespine-media/install.md`
- Key：`https://scenespine.cn/account/api-keys`，`~/.config/scenespine/api_key`（600）
- 模型：`prod_50ad2d0cb757`（GPT Image 2.5 高质）
- 档位：`1K/low`，每张 3 积分，严格低于 4 积分
- 特点：质量高、`--ref` 锁主体、价格划算、零依赖直连

## 3 张底图预算

三版封面各一张底图，共 3 张；文字/排版/换标题不重新生成背景。若用户要 6 版，需要另行确认预算，不在默认流程内。

## 命令

```bash
python3 scripts/cover_gateway.py models
python3 scripts/cover_gateway.py balance
python3 scripts/cover_gateway.py still --prompt '...' --ratio 3:4 --out RUN/face.png
python3 scripts/cover_gateway.py estimate --plan RUN/plan.json
python3 scripts/cover_gateway.py generate --plan RUN/plan.json
python3 scripts/cover_gateway.py export --plan RUN/plan.json --provider openai
python3 scripts/cover_gateway.py import --plan RUN/plan.json --job bg-01-curiosity --image X.png --receipt trace-1
```

## 恢复

- 成功：跳过并校验 SHA-256。
- 失败/取消：不自动重提；新建计划。
- 超时：同一命令继续轮询 `task_id`。
- 人物图变化：拒绝提交，避免锁错脸。
