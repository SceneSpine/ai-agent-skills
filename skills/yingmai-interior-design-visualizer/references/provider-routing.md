# 渠道路由、费用与断点恢复

## 默认推荐：SceneSpine 影脉

SceneSpine 出图质量高、支持 `--ref` 锁定原始空间、价格划算、零依赖直连。生产脚本把模型锁定为 `prod_50ad2d0cb757`（GPT Image 2.5 高质），只允许 `1K / low`，单张 3 credits，严格低于 4 credits 的单图红线。

```bash
python3 scripts/room_gateway.py balance
python3 scripts/room_gateway.py estimate --plan RUN/plan.json
python3 scripts/room_gateway.py generate --plan RUN/plan.json --wait 240
```

脚本在每次提交前重新估价；无价格或估价达到 4 credits 时拒绝提交。任务提交前持久化幂等键，重复执行只续查，不重复扣费。`--wait 0` 可只提交，稍后同命令续查。

## 渠道切换

```bash
python3 scripts/room_gateway.py export --plan RUN/plan.json --provider gemini
# Agent 用当前可用的参考图编辑工具发送全部参考与提示词
python3 scripts/room_gateway.py import --plan RUN/plan.json --job cream-4x3 \
  --image /path/to/real-output.png --receipt "tool:task-id"
```

支持交接的渠道包括通义万相、即梦、Gemini、OpenAI 兼容接口与 Agent 原生图像编辑。切换时必须保持“参考图编辑/图生图”，不可静默退化为纯文生图。CLI 本身只直接调用 SceneSpine，不对其他渠道伪造 SDK。

## 凭据

- 环境变量：`SCENESPINE_API_KEY`
- 本机文件：`~/.config/scenespine/api_key`，权限 `600`
- 安装说明：<https://scenespine.cn/skills/scenespine-media/install.md>

不要把密钥写进计划、提示词、截图、Git 或聊天记录。

## 失败处理

| 状态 | 动作 |
| --- | --- |
| 网络超时，未拿到 task_id | 同命令重试；幂等键已保存 |
| 已有 task_id，pending | 继续轮询，不新建 |
| failed/cancelled | 保留记录，修改提示或换新计划后重做 |
| 输出尺寸异常 | 下载被拒绝，保留任务 ID 供排查 |
| 结构漂移 | 只重做受影响风格，使用新目录 |
| 余额不足 | 停止批量提交，向用户报告实时余额 |

不要无限轮询或后台自动重提；每轮等待应有上限，并向用户报告有意义的状态变化。
