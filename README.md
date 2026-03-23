<h1 align="center">🐈 CleanClaw</h1>

<p align="center">
  <img src="generated_images/cleanclaw_20260323_175626_184396.png" alt="CleanClaw Logo" style="width: 220px; height: 220px; object-fit: cover; border-radius: 50%;">
</p>

<p align="center">
  <strong>A minimal, single-file AI Agent for learning modern agent architecture fast.</strong>
</p>

<p align="center">
  <a href="README_zh.md"><strong>中文文档</strong></a> •
  <a href="#-60-second-demo"><strong>60-Second Demo</strong></a> •
  <a href="#-architecture-overview"><strong>Architecture</strong></a> •
  <a href="#-contributing"><strong>Contributing</strong></a>
</p>

<p align="center">
  <img alt="Educational First" src="https://img.shields.io/badge/Educational%20First-Yes-5b8cff">
  <img alt="Single File" src="https://img.shields.io/badge/Single%20File-Yes-2ea44f">
  <img alt="Core Pattern" src="https://img.shields.io/badge/Core-ReAct%20%2B%20Tools-8a63d2">
</p>

## ⚡ 60-Second Demo

```bash
uv venv
uv pip install openai
export OPENAI_API_KEY="your-api-key"
uv run python cleanclaw.py
```

Try this first prompt:

```text
Help me inspect current directory files and summarize them in 3 bullets.
```

## 🎯 Purpose

CleanClaw puts the core logic in a single `cleanclaw.py` file, helping you quickly understand the critical paths of modern Agents:

- Message Bus
- ReAct Loop (Reason + Act)
- Tool Calling
- CLI Interaction

It is perfectly suited for students, researchers, and engineers to "read easily, run smoothly, and modify freely."

## 🤝 Contributing

If you want to help CleanClaw grow, start with these Good First Tasks:

- Add one reusable demo scenario with expected terminal output.
- Implement one minimal channel adapter (start from Telegram).
- Add one provider adapter while keeping current behavior unchanged.
- Improve memory baseline with simple session persistence.
- Add one structured runtime log output path.

To contribute, open an issue with prefix `[Good First Task]` and submit a focused PR.

## 🙏 Acknowledgements

- Thanks to [nanobot](https://github.com/HKUDS/nanobot): CleanClaw's engineering ideas and code skeleton evolved from a simplified version of nanobot.
- Thanks to [CleanRL](https://github.com/vwxyzjn/cleanrl): The source of the single-file, educational-first philosophy.

## 🏗️ Architecture Overview

The current version contains 4 minimal core components:

| Component | Description |
|-----------|-------------|
| 🚌 Message Bus | Async queue decoupling user input from Agent reasoning |
| 🛠️ Tool System | Executes external commands via `run_shell` (tool name: `execute_shell`) |
| 🧠 Agent Loop | ReAct main loop with LLM + tool calling |
| 📱 CLI Channel | Command-line interface for input and output |

## 🚀 Quick Start

### 1) Install Dependencies

```bash
uv venv
uv pip install openai
```

### 2) Configure Environment Variables

```bash
export OPENAI_API_KEY="your-api-key"
export TEXT_MODEL="qwen3.5-plus"
export IMAGE_MODEL="nanobanana"
# export MODEL="gpt-4o-mini"  # fallback default when TEXT_MODEL is unset
# export OPENAI_BASE_URL="http://..."
# export DISABLE_TOOLS="true"
# export IMAGE_OUTPUT_DIR="generated_images"
# export IMAGE_ASPECT_RATIO="1:1"
# export IMAGE_SIZE="1K"
# export IMAGE_MIME_TYPE="image/png"
# export IMAGE_PERSON_GENERATION="ALLOW_ALL"
# export IMAGE_EXTRA_BODY_JSON='{"responseModalities":["TEXT","IMAGE"],"imageConfig":{"aspectRatio":"1:1","imageSize":"1K","imageOutputOptions":{"mimeType":"image/png"},"personGeneration":"ALLOW_ALL"}}'
```

### 3) Run

```bash
uv run python cleanclaw.py
```

## 💡 Usage Example

```text
🐈 CleanClaw (type 'exit' to quit)

👤 You: 帮我看看当前目录有哪些文件 (Help me check what files are in the current directory)

[🛠️] Running: ls -la

🤖 CleanClaw:
当前目录下有以下文件 (The following files are in the current directory):
- cleanclaw.py
- README.md
- __pycache__/
...
```

## 🖼️ Text-to-Image (Multimodal) Example

`cleanclaw` now supports text-to-image generation via the `/img` prefix and forwards `responseModalities + imageConfig`.
Normal chat requests use `TEXT_MODEL`, while `/img` requests use `IMAGE_MODEL` (fallback chain: `IMAGE_MODEL -> TEXT_MODEL -> MODEL`).

```text
👤 You: /img Create a minimalist banana logo for an open-source AI project, flat style, white background, 1:1

🤖 CleanClaw:
[Image URL] https://...
# or
[Image File] /absolute/path/to/generated_images/cleanclaw_*.png
```

When the provider returns base64 image data (including long raw base64 text), the client auto-saves it to `IMAGE_OUTPUT_DIR` (default: `generated_images/`) and prints `[Image File] /absolute/path/...` instead of dumping base64 to terminal.

## 🔧 Code Structure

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

### Short-term TODOs

1. Skills Mechanism: Add pluggable skill registration and invocation capabilities.
2. Default Tools Expansion: Add more built-in tools (e.g., WebSearch).
3. Bridge the core capability gap with nanobot / OpenClaw (see below).

### Core Capabilities Comparison (CleanClaw vs nanobot vs OpenClaw)

| Capability Area | CleanClaw (Current) | nanobot | OpenClaw | CleanClaw Priority |
| --- | --- | --- | --- | --- |
| Multi-Channel Support | CLI only | Supports chat channels with adapters | Supports multiple interaction entry points | High |
| Multi-Provider Abstraction | Single OpenAI-style interface | Unified provider abstraction | Pluggable model/provider routing | High |
| Memory System | No durable user/session memory | Persistent memory with management | Structured memory and retrieval | High |
| Tool Governance & Safety | Basic shell tool only | Permission boundaries and safer tool flow | Rich tool protocol and extensibility | Medium |
| Task Scheduling & Heartbeat | Not supported | Built-in cron/heartbeat capabilities | Supports scheduled and long-running workflows | High |
| Observability & Debugging | Minimal runtime visibility | Better structured runtime handling | Stronger tracing/debugging ergonomics | Medium |
| Plugin / Skills Ecosystem | Manual integration only | Skills-oriented extension model | Plugin-style extensibility focus | Medium |

### CleanClaw Next Integration Priorities

1. Multi-Channel Support (Telegram/Slack/Feishu/Email adapters)
2. Multi-Provider Abstraction (unified provider layer + compatibility strategy)
3. Memory System (session/user persistence + compression)
4. Task Scheduling & Heartbeat (cron + periodic task loop)
5. Tool Governance Baseline (permission boundary + retry/circuit-breaker basics)

## 📄 License

MIT License - Free to use, modify, and distribute.

---

**🐈 CleanClaw - Keep it simple, keep it clean.**
