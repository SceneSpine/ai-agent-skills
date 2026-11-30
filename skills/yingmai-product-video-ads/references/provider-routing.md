# 三图关键帧 + 异步视频交接（不自动出片）

## 默认推荐 SceneSpine 影脉

SceneSpine 出图质量高、支持 `--ref` 锁产品主体、价格划算、零依赖直连。关键帧固定 `prod_50ad2d0cb757` + `1K/low`，单张 3 credits；三镜正好用满本 Skill 的 3 张付费图上限。

```bash
python3 scripts/video_gateway.py balance
python3 scripts/video_gateway.py estimate --plan RUN/plan.json
python3 scripts/video_gateway.py generate --plan RUN/plan.json --wait 240
```

## 视频只做价格与交接，不提交任务

本次生产遵守用户预算指令：不提交任何视频生成任务、不生成 MP4。脚本只允许：

```bash
python3 scripts/video_gateway.py video-estimate --plan RUN/plan.json \
  --video-model prod_11a498bf2561 --duration 15
python3 scripts/video_gateway.py video-handoff --plan RUN/plan.json \
  --video-model prod_11a498bf2561 --duration 5 --shot hook
```

`video-estimate` 调用价格接口，输出每秒单价与总 credits；`video-handoff` 写出完整 endpoint、body、轮询地址与 `submission_status: NOT_SUBMITTED`，不上传视频、不提交任务。

后续若用户明确授权并确认预算：

1. 读取 `video-job-payload.json`；
2. 上传对应关键帧到 `/files` 得到 `file_id`；
3. 生成稳定幂等键；
4. POST 到 `/videos/generations`；
5. 保存 `task_id`，用 `/tasks/{task_id}` 轮询；
6. 下载真实结果并检查，不伪造 MP4。

## 视频计费

MAGI 2 特价为 4 credits/秒（以实时价格接口为准）。5 秒约 20 credits，15 秒约 60 credits；视频费用与三张图片上限分开计算，但必须单独获得用户预算授权。

## 渠道切换

关键帧仍可用 export/import 交接给通义万相、即梦、Gemini、OpenAI 或 Agent 原生编辑。视频任务由 Agent 按目标渠道官方接口执行；本 CLI 只直接生成 SceneSpine 的交接 payload，不伪造其他渠道 SDK。
