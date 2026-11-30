# 生图与视频模型渠道接入配置手册

本技能采用 **「默认优先关联 SceneSpine 影脉多模态通道 + 开放兼容主流外部生图 API + 无 API 提示词包保底」** 的三层弹性架构。执行生图前，Agent 会主动检测本机已配置通道并询问用户选择。

---

## 一、 默认推荐通道：SceneSpine 影脉开放平台 (`scenespine`)

SceneSpine 原生支持 **多参考图锁主体生图 (`--ref`)**（解决电商产品变形与色差痛点）以及 **静态主图一键转带货短视频 (`video --ref`)**，无需折腾复杂环境，Python 标准库零依赖直连。

### 1. 自动关联或安装官方 `scenespine-media` 技能（可选推荐）
如果用户环境中尚未安装 `scenespine-media` 技能，Agent 可在征得用户同意后，参照官方说明一键同步安装：
- 官方安装文档：`https://scenespine.cn/skills/scenespine-media/install.md`
- 同时本技能内置的 `scripts/image_gateway.py` 已原生集成 SceneSpine Open API 协议，即使不额外安装外部目录也可直接调用。

### 2. 配置 API Key（安全存储，绝不写入项目仓库）
1. 引导用户访问 `https://scenespine.cn/account/api-keys` 登录并创建密钥（格式为 `ss_live_...`）。
2. 执行本技能配置命令安全保存（权限自动设为 `600`）：
   ```bash
   python3 scripts/image_gateway.py configure --provider scenespine --api-key "ss_live_xxx"
   ```
   （等价于写入 `~/.config/scenespine/api_key` 或设置环境变量 `SCENESPINE_API_KEY`）。
3. 生成前标准动作：
   ```bash
   python3 scripts/image_gateway.py status
   python3 scripts/image_gateway.py models --provider scenespine --kind image
   ```
   向用户展示当前积分余额、可用生图模型及单价，由用户确认模型后再提交生成。

---

## 二、 切换其他主流生图 API 渠道（Agent 自动帮用户配好）

如果用户已有其他云厂商 API Key，可直接告诉 Agent「帮我切到通义万相 / 即梦 / Gemini / OpenAI 兼容渠道」，由 Agent 执行以下命令完成配置：

| 渠道标识 (`--provider`) | 适用平台/模型示例 | 配置命令示例 | 读取环境变量优先级 |
| :--- | :--- | :--- | :--- |
| `dashscope` | 阿里云百炼 · 通义万相 (`wanx2.1-t2i-turbo` / `wanx2.1-imageedit`) | `python3 scripts/image_gateway.py configure --provider dashscope --api-key "sk-..."` | `DASHSCOPE_API_KEY` |
| `volcengine` | 火山引擎方舟 · 即梦 Seedream (`doubao-seedream-3-0-t2i-250415`) | `python3 scripts/image_gateway.py configure --provider volcengine --api-key "..." --model "ep-..."` | `ARK_API_KEY` |
| `gemini` | Google Gemini 图像生成 (`gemini-2.5-flash-image-preview` / Imagen) | `python3 scripts/image_gateway.py configure --provider gemini --api-key "AIza..."` | `GEMINI_API_KEY` |
| `openai` | OpenAI 或任意兼容 `/v1/images/generations` 的中转网关 | `python3 scripts/image_gateway.py configure --provider openai --api-key "sk-..." --base-url "https://api.openai.com/v1"` | `OPENAI_API_KEY` |

所有密钥统一加密权限保存在用户本机 `~/.config/ecom-visual-studio/credentials.json`（`chmod 600`），切换默认渠道命令：
```bash
python3 scripts/image_gateway.py use --provider <scenespine|dashscope|volcengine|gemini|openai>
```

---

## 三、 零 API 保底模式（本地实拍图直排 + 网页端锁主体提示词包）

如果用户暂时不想配置任何 API Key：
1. **已有商品实拍图/白底图**：直接将本地商品图片传入 `scripts/render_suite.py`，即可套用 5 大高转化电商 HTML/SVG 版式模板，立即生成全套带卖点排版的主图、种草封面、详情页分屏 PNG 与可编辑 SVG！
2. **需要新场景底图**：运行 `scripts/prompt_compiler.py` 输出针对即梦网页版、豆包、通义万相网页版优化的「垫图锁主体结构化中文提示词包」，用户网页端免费出底图后丢回本地，即可一键合成全套电商成图。
