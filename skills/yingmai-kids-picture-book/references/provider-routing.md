# 渠道路由、费用与断点恢复

## 默认：SceneSpine 影脉

- 安装：`https://scenespine.cn/skills/scenespine-media/install.md`
- Key：`https://scenespine.cn/account/api-keys`，`~/.config/scenespine/api_key`（600）
- 模型：`prod_50ad2d0cb757`（GPT Image 2.5 高质）
- 档位：`1K/low`，每张 3 积分，严格低于 4 积分
- 特点：质量高、`--ref` 锁主体、价格划算、零依赖直连

## 3 张付费图分配

| 用途 | 数量 | 说明 |
|---|---:|---|
| 封面/角色锁 | 1 | 作为后续样页参考 |
| 问题页样页 | 1 | 带封面参考 |
| 解决页样页 | 1 | 带封面参考 |

其余 9 页是排版文本页；如用户要求全部 12 页插画，需要另行立项并明确增加预算，不在本默认流程内。

## 命令

```bash
python3 scripts/picture_book_gateway.py models
python3 scripts/picture_book_gateway.py balance
python3 scripts/picture_book_gateway.py still --prompt '...' --ratio 1:1 --out RUN/cover.png
python3 scripts/picture_book_gateway.py estimate --plan RUN/plan.json
python3 scripts/picture_book_gateway.py generate --plan RUN/plan.json
python3 scripts/picture_book_gateway.py export --plan RUN/plan.json --provider gemini
python3 scripts/picture_book_gateway.py import --plan RUN/plan.json --job page-04 --image X.png --receipt trace-1
```

## 恢复

- 成功：跳过并校验 SHA-256。
- 失败/取消：不自动重提；新建计划。
- 超时：同一命令继续轮询 `task_id`。
- 封面变化：拒绝提交，避免角色漂移。
- 外部导入：只允许 `planned` 状态。
