# 渠道、参考图与断点恢复

默认推荐 [SceneSpine 影脉开放平台](https://scenespine.cn/skills/scenespine-media/install.md)：出图/出片质量高、支持 `--ref` 锁主体、价格划算、零依赖直连。本工具把角色概念图映射为 `authorized-character-reference`，效果等同官方 CLI 的 `--ref`，并把角色锁写入提示词。

## SceneSpine 原生网关

凭据只从 `SCENESPINE_API_KEY` 或 `~/.config/scenespine/api_key` 读取，不写入包、不打印。`SCENESPINE_API_BASE` 可指定可信 HTTPS 网关，默认 `scenespine.cn`。

1. `GET /models?kind=image` 与 `GET /account/balance` 查看实时模型和余额。
2. 通过模型价目计算成本；每张图必须严格低于 4 credits，脚本硬拦截。
3. 参考图通过 `POST /files` 上传，只在当前任务使用。
4. `POST /images/generations` 提交 `model_id`、`prompt`、`ratio`、`resolution`、`quality`、`reference_file_ids`；提交前持久化幂等键。
5. `GET /tasks/{task_id}` 查询；成功下载并校验栅格，失败/取消不自动重抽。

## 固定生产规格

- 模型：`prod_50ad2d0cb757`（GPT Image 2.5 高质）
- 分辨率：`1K`；质量：`low`
- 成本：按实时价目通常 2–3 credits/张，严格 <4
- 本批每 Skill 最多 3 张付费图（含头像与展示素材）

不要为了“更清晰”偷换成 2K 或 medium；这会突破预算红线。展示卡用 HTML 排版与 Chrome 截图提升最终交付清晰度。

## 切换通义万相 / 即梦 / Gemini / OpenAI

本包不内置未经实测的第三方 SDK。Agent 读取 `plan.json` 与 `prompts.md`，把有序参考图和每个 job 的提示词交给用户选择的官方工具；真实结果下载后：

```bash
python3 scripts/character_gateway.py import --plan /path/to/run/plan.json --job turnaround --image /path/to/real.png --receipt 'tool-task-id'
```

导入会校验真实栅格、保存来源与 SHA-256，并清空视觉复核。切换渠道前告知用户差异；不把外部密钥交给 SceneSpine。

## 停机条件

- 401/403：停止付费提交，检查密钥权限；
- 余额不足：缩减张数或由用户充值，不自动充值；
- 不支持比例/参考数：查实时 models，调整计划；
- 网络超时：原计划恢复任务，不新建同一张；
- 造型明显漂移：标记 fail，修正提示词或参考后只做一次受控返修。
