<h1 align="center">🐈 CleanClaw</h1>

<p align="center">
  <img src="generated_images/cleanclaw_20260323_175626_184396.png" alt="CleanClaw Logo" style="width: 220px; height: 220px; object-fit: cover; border-radius: 50%;">
</p>

<p align="center">
  <strong>一个极简的单文件 AI Agent，帮你快速理解现代 Agent 架构。</strong>
</p>

<p align="center">
  <a href="README.md">English</a> • 
  <span>教育优先</span> • 
  <span>单文件设计</span> • 
  <span>ReAct + Tools</span>
</p>

## ⚡ 60 秒 Demo

```bash
uv venv
uv pip install openai
export OPENAI_API_KEY="your-api-key"
uv run python cleanclaw.py
```

建议先试这个首条提示词：

```text
帮我查看当前目录文件，并用 3 条要点总结。
```

## 🎯 项目目标

CleanClaw 将核心逻辑放在单文件 `cleanclaw.py` 中，帮助你快速理解现代 Agent 的关键路径：

- 消息总线（Message Bus）
- ReAct 循环（Reason + Act）
- Tool Calling
- CLI 交互

它适合学生、研究者、工程师用来“看得懂、跑得通、改得动”。

## 🤝 参与贡献

如果你想帮助 CleanClaw 快速增长，可优先认领这些 Good First Tasks：

- 增加一个可复用 Demo 场景与预期终端输出。
- 实现一个最小通道适配器（优先 Telegram）。
- 增加一个 provider 适配，同时保持现有行为不变。
- 增强 memory 基线能力（先做会话级持久化）。
- 增加一条结构化运行日志输出链路。

贡献方式建议：先提一个带 `[Good First Task]` 前缀的 issue，再提交聚焦的小 PR。

## 🙏 致谢

- 感谢 [nanobot](https://github.com/HKUDS/nanobot)：CleanClaw 的工程思路与代码骨架基于 nanobot 的简化版本演化而来。
- 感谢 [CleanRL](https://github.com/vwxyzjn/cleanrl)：单文件、教育优先（single-file, educational-first）的理念来源。

## 🏗️ 架构概览

当前版本包含 4 个最小核心组件：

| 组件 | 说明 |
|---|---|
| 🚌 Message Bus | 用异步队列解耦输入与 Agent 推理 |
| 🛠️ Tool System | 通过 `run_shell` 执行外部命令（工具名：`execute_shell`） |
| 🧠 Agent Loop | LLM + tool calling 的 ReAct 主循环 |
| 📱 CLI Channel | 命令行会话入口与输出 |

## 🚀 快速开始

### 1) 安装依赖

```bash
uv venv
uv pip install openai
```

### 2) 配置环境变量

```bash
export OPENAI_API_KEY="your-api-key"
export TEXT_MODEL="qwen3.5-plus"
export IMAGE_MODEL="nanobanana"
# export MODEL="gpt-4o-mini"  # 当 TEXT_MODEL 未设置时作为回退默认值
# export OPENAI_BASE_URL="http://..."
# export DISABLE_TOOLS="true"
# export IMAGE_OUTPUT_DIR="generated_images"
# export IMAGE_ASPECT_RATIO="1:1"
# export IMAGE_SIZE="1K"
# export IMAGE_MIME_TYPE="image/png"
# export IMAGE_PERSON_GENERATION="ALLOW_ALL"
# export IMAGE_EXTRA_BODY_JSON='{"responseModalities":["TEXT","IMAGE"],"imageConfig":{"aspectRatio":"1:1","imageSize":"1K","imageOutputOptions":{"mimeType":"image/png"},"personGeneration":"ALLOW_ALL"}}'
```

### 3) 运行

```bash
uv run python cleanclaw.py
```

## 💡 使用示例

```text
🐈 CleanClaw (type 'exit' to quit)

👤 You: 帮我看看当前目录有哪些文件

[🛠️] Running: ls -la

🤖 CleanClaw:
当前目录下有以下文件:
- cleanclaw.py
- README.md
- __pycache__/
...
```

## 🖼️ 文生图（多模态）示例

`cleanclaw` 现已支持通过 `/img` 前缀触发文生图请求（会透传 `responseModalities + imageConfig`）。
普通文本对话使用 `TEXT_MODEL`，`/img` 请求使用 `IMAGE_MODEL`（回退链路：`IMAGE_MODEL -> TEXT_MODEL -> MODEL`）。

```text
👤 You: /img 生成一个适合开源 AI 项目的极简香蕉 logo，扁平化，白底，1:1

🤖 CleanClaw:
[Image URL] https://...
# 或
[Image File] /absolute/path/to/generated_images/cleanclaw_*.png
```

当服务端返回 base64 图像时（包括原始长 base64 文本），客户端会自动保存到 `IMAGE_OUTPUT_DIR`（默认 `generated_images/`），并在终端输出 `[Image File] /absolute/path/...`，避免直接刷屏输出 base64。

## 🔧 代码结构

```text
cleanclaw.py (~80 lines)
├── MessageBus      # Async message queue
├── run_shell()     # Tool: execute shell commands
├── TOOLS           # Tool schema for LLM
├── agent_loop()    # ReAct reasoning loop
├── cli()           # Terminal interface
└── main()          # Entry point
```

## 🧭 Roadmap / TODO

### 近期 TODO

1. Skills 机制：增加可插拔技能注册与调用能力。
2. 默认工具扩展：补充更多内置工具（例如 WebSearch）。
3. 与 nanobot / OpenClaw 的核心能力差距补齐（见下）。

### 核心能力对比（CleanClaw vs nanobot vs OpenClaw）

| 能力维度 | CleanClaw（当前） | nanobot | OpenClaw | CleanClaw 优先级 |
| --- | --- | --- | --- | --- |
| 多通道支持 | 仅 CLI | 支持多聊天通道适配 | 支持多种交互入口 | 高 |
| 多 Provider 抽象 | 单一 OpenAI 风格接口 | 统一 provider 抽象 | 可插拔模型/provider 路由 | 高 |
| Memory 系统 | 暂无用户/会话持久记忆 | 具备持久记忆与管理能力 | 具备结构化记忆与检索能力 | 高 |
| 工具治理与安全 | 仅基础 shell 工具 | 具备权限边界与更安全的工具流 | 工具协议更丰富、扩展性更强 | 中 |
| 任务调度与心跳 | 暂不支持 | 内置 cron/heartbeat 能力 | 支持调度与长期工作流 | 高 |
| 可观测性与调试 | 运行时可见性较弱 | 运行结构化能力更好 | 追踪/调试能力更强 | 中 |
| 插件 / Skills 生态 | 主要靠手工集成 | 偏向 Skills 化扩展模型 | 偏向插件化扩展模型 | 中 |

### CleanClaw 后续优先集成功能

1. 多通道支持（Telegram/Slack/Feishu/Email 适配）
2. 多 Provider 抽象（统一 provider 层 + 兼容策略）
3. Memory 系统（会话/用户持久化 + 压缩）
4. 任务调度与心跳（cron + 周期任务循环）
5. 工具治理基础能力（权限边界 + 重试/熔断基础）

## 📄 License

MIT License - Free to use, modify, and distribute.

---

**🐈 CleanClaw - Keep it simple, keep it clean.**
