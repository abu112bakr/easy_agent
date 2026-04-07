# 🤖 easy_agent

> A robust, resource-efficient AI agent powered by local Large Language Models — built to run fast on everyday hardware.

---

## 📌 Overview

**easy_agent** is a LangChain-based AI agent designed to interact with real-world APIs, manage tasks, and remember user context — all while running entirely on your local machine using lightweight, high-performance language models.

Unlike cloud-dependent AI solutions that require expensive infrastructure or API subscriptions, **easy_agent** is built around the philosophy that powerful AI should be accessible, private, and fast — even on modest hardware.

---

## ✨ Features

### 🔐 API Authentication Tool
The agent can autonomously log into protected REST APIs using a `POST /login` endpoint, retrieve a JWT Bearer token, and store it securely in a shared memory module for use across all subsequent API calls — no manual token management required.

### 📋 Task Management Tool
Once authenticated, the agent can fetch, display, and reason about tasks from a backend API. It automatically triggers login if no token is present, ensuring a seamless experience without interrupting the user.

### 🧠 Persistent Memory (Identity Store)
The agent maintains a personal `identity.md` file where it saves facts about the user — such as their name, preferences, and role. This memory persists across sessions, so the user never has to repeat themselves. The agent reads from this file at the start of every conversation.

### 📧 Email Tool (SMTP)
The agent is equipped with an SMTP-based email tool that allows it to compose and send emails programmatically using credentials securely loaded from environment variables.

### 🔧 Modular Tool Architecture
All tools are organized as a Python package (`my_tools/`) and exported through a single `all_tools` list. Adding a new tool is as simple as creating a new file and registering it — no changes to the core agent logic required.

### 🔒 Secure Credential Management
All sensitive credentials (API URLs, usernames, passwords, email configs) are stored in a `.env` file and loaded via `python-dotenv`. No secrets are ever hardcoded into the source.

---

## ⚙️ How It Works

```
User Input (CLI)
      │
      ▼
  LangChain Agent  ←──── System Prompt + Memory Context
      │
      ├──▶ login_and_get_token()   →  POST /login  →  JWT Token saved
      │
      ├──▶ show_all_tasks()        →  GET /task    →  Bearer Token used
      │
      ├──▶ save_user_info()        →  Writes to memory/identity.md
      │
      ├──▶ read_user_info()        →  Reads from memory/identity.md
      │
      └──▶ send_email()            →  SMTP Gmail
```

The agent is driven by a local LLM via **Ollama**. The model reads the tool docstrings to decide which tool to call and when — no hardcoded decision logic. The agent loop runs continuously in the terminal, accepting natural language input from the user.

---

## 🖥️ Local LLM — The Core Philosophy

**easy_agent** is intentionally designed to run on local Small Language Models (SLMs) rather than relying on cloud-hosted APIs like OpenAI or Anthropic.

### Why Local?

| Concern | Cloud LLM | easy_agent (Local) |
|---|---|---|
| Privacy | Data leaves your machine | Fully offline, data stays local |
| Cost | Pay-per-token | Free after setup |
| Speed | Network latency | Runs at hardware speed |
| Availability | Requires internet | Works offline |
| Hardware | N/A | Runs on everyday laptops |

### Models Used

The agent is configured to run with **Granite** and **Qwen** model families via [Ollama](https://ollama.com), both of which are optimised for instruction-following and tool use while remaining small enough to run efficiently on consumer hardware with limited VRAM.

```python
LLM_MODEL       = "granite4:3b"   # Fast, efficient, great for tool calling
LLM_TEMPERATURE = 0               # Deterministic outputs
LLM_CONTEXT_WINDOW = 16384        # Sufficient for multi-turn agent tasks
```

A 3B parameter model is enough to drive complex multi-tool agent workflows when the tools are well-described and the prompts are clean — this project proves that.

---

## 🗂️ Project Structure

```
easy_agent/
├── main.py                  # Agent entry point and CLI loop
├── .env                     # Secrets and configuration (not committed)
├── memory/
│   └── identity.md          # Persistent user memory (auto-created)
└── my_tools/
    ├── __init__.py           # Exports all_tools list
    ├── token_store.py        # Shared JWT token state
    ├── loogin_tool.py        # API authentication tool
    ├── show_tasks_tool.py    # Task fetching tool
    ├── memory_tool.py        # Read/write persistent memory
    └── email_tool.py         # SMTP email tool
```

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/your-username/easy_agent.git
cd easy_agent
```

### 2. Install dependencies

```bash
pip install langchain langchain-ollama langchain-core python-dotenv requests
```

### 3. Install and run Ollama

```bash
# Install Ollama from https://ollama.com
ollama pull granite4:3b
```

### 4. Configure your `.env` file

```properties
API_BASE_URL=http://localhost:8080
API_USERNAME=your_username
API_PASSWORD=your_password

EMAIL=your@gmail.com
PASSWORD=your_app_password
```

### 5. Run the agent

```bash
python main.py
```

---

## 💡 Example Interactions

```
📝 Enter a task for the agent: My name is Cod
💾 Saved to memory: User name is Cod
✅ Got it! I'll remember your name is Cod.

📝 Enter a task for the agent: What's my name?
📖 Reading from memory...
✅ Your name is Cod!

📝 Enter a task for the agent: Show me all tasks
⚠️  No token found. Logging in automatically...
🔑 JWT Token received: eyJhbGci...
📋 Total tasks fetched: 16
✅ Here are all the current tasks: ...
```

---

## 📚 What I Learned Building This

Building **easy_agent** from scratch was a deep hands-on journey into LangChain, Python architecture, and local AI. Here is what I personally took away:

**LangChain Tool Design** — The `@tool` decorator is deceptively simple. The real skill is writing good docstrings, because the LLM reads them to decide when and how to call each tool. A poorly written docstring means the tool never triggers.

**Python Module Scoping** — One of the trickiest bugs in this project was understanding that `global auth_token` in two different files does *not* mean they share state. This led to building `token_store.py` as a shared singleton — a pattern I now understand deeply.

**Relative Imports in Packages** — Learning the difference between `import token_store` (system path) and `from . import token_store` (relative, same package) was a real turning point in how I structure Python projects.

**Local LLMs Are More Capable Than Expected** — I was surprised how well a 3B parameter model handles multi-step tool calling. The key is clear prompts and well-named tools — not model size.

**Environment Variable Discipline** — Debugging why `os.getenv("EMAIL")` returned `None` when the `.env` had `EMAIL_USERNAME` taught me to be precise and consistent with naming conventions across config files and code.

**Agent Loop Design** — Designing the CLI loop in `main.py` with proper error handling, interrupt catching, and continuous input taught me how production agent systems manage state and failures gracefully.

**Auto-login Pattern** — Using `.invoke({})` to call one tool from inside another — rather than returning an error and asking the user to login manually — was a meaningful step toward building a truly autonomous agent.

---

## 📄 License

MIT License — feel free to use, modify, and build on this project.

---

> Built with ❤️ using LangChain, Ollama, and a commitment to keeping AI local, fast, and accessible..