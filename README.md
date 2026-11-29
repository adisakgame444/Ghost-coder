# 👻 Ghost-Coder

Autonomous AI Agent for Reverse Engineering, Deobfuscation, and Code Intelligence.
**100% Free, Zero-Budget, Runs Locally on Your RTX 4060 GPU.**

---

## 🚀 Key Features
- **Local & Uncensored Brain**: Powered by local LLMs (e.g. `qwen2.5-coder:7b` or `deepseek-coder:6.7b`) via Ollama.
- **De-obfuscation Engine**: Decodes hex, unicode escapes, base64 strings, and parses Python AST.
- **Binary & PE Analyzer**: Inspects Windows PE (.exe / .dll) headers, Linux ELF, computes section entropy (detects packers/cryptors), and extracts strings.
- **ReAct Agent Loop**: Autonomous problem-solving with tools (Reads, Writes, Analyzes, Runs shell commands in isolated workspace).

---

## 🛠️ Quick Setup (5 Minutes)

### Step 1: Install Ollama (If not already installed)
1. Download Ollama for Windows from [https://ollama.com/download](https://ollama.com/download)
2. Run the installer.
3. Open your terminal and pull the recommended coding model:
   ```bash
   ollama pull qwen2.5-coder:7b
   ```
   *(This model takes ~4.7 GB VRAM, running at 50-80 tokens/sec on your RTX 4060!)*

### Step 2: Install Ghost-Coder Dependencies
In `C:\Users\User\ghost-coder`:
```bash
pip install -r requirements.txt
```

### Step 3: Launch Ghost-Coder
```bash
python main.py
```

---

## 📂 Project Structure
```
ghost-coder/
├── agent/               # ReAct loop, prompts, memory
├── tools/               # RE tools (PE analyzer, Deobfuscator, File ops, Shell)
├── providers/           # Ollama client and local model connectors
├── workspace/           # Safe working directory for files to analyze
├── config.py            # Environment configuration
├── main.py              # Interactive Terminal CLI
└── requirements.txt     # Lightweight Python dependencies
```
