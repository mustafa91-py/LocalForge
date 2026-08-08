# Local Autonomous Software Agent 🚀

A lightweight, high-performance local autonomous agent framework powered by **Ollama** (utilizing Gemma for architectural planning and Qwen-Coder for code generation). Designed to run entirely offline, this system plans, executes, tests, and self-corrects code within a local workspace while maintaining persistent memory and hash-optimized file management.

---

## ✨ Key Features

- **🧠 Dual-Model Specialization**: Separates high-level strategic reasoning (*Architect - Gemma*) from precise implementation (*Coder - Qwen-Coder*).
- **⚡ Hash-Based File Caching**: Computes MD5 hashes of workspace files and caches contents in SQLite, eliminating redundant disk I/O and accelerating iteration cycles.
- **💾 Persistent Memory & Self-Correction**: Records error resolutions and lessons learned into a local database (`SEARCH_MEMORY` & `LEARN`), preventing the agent from repeating past mistakes.
- **🔄 Loop Detection & Sliding Window Context**: Automatically identifies stagnant execution loops and trims context windows to maintain peak LLM performance and token efficiency.
- **🛡️ Automated Git Checkpoints**: Automatically stages and commits workspace changes after every successful action, providing native rollback safety.
- **🛡️ Robust XML & Markdown Parsing**: Resilient response parser that handles malformed model tags, markdown formatting quirks, and JSON-like wrappers smoothly.

---

## 📂 Project Structure

```text
├── config.py         # Model endpoints, paths, and configuration settings
├── db_manager.py     # SQLite database operations (logs, lessons, file cache)
├── llm_service.py    # Optimized Ollama session wrapper
├── prompts.py        # System instructions and prompt templates for Architect & Coder
├── tools.py          # File operations, command runner, MD5 hashing, and Git integration
└── main.py           # Core agent execution loop, robust parsing, and loop detection
```

---

## 🛠️ Prerequisites & Installation

1. **Python 3.10+** installed on your system.
2. **Ollama** running locally. Download it from [ollama.com](https://ollama.com).
3. Pull the required models:
   ```bash
   ollama pull gemma2:12b
   ollama pull qwen2.5-coder:7b-instruct
   ```
   *(Note: You can configure your preferred model tags in `config.py`).*

4. Clone the repository and navigate into the directory:
```bash
git clone [https://github.com/mustafa91-py/LocalForge.git](https://github.com/mustafa91-py/LocalForge.git)
cd LocalForge ```

5. Install dependencies (standard library + `requests`):
   ```bash
   pip install requests
   ```

---

## 🚀 Usage

Run the main agent script:
```bash
python main.py
```

When prompted, enter your natural language goal (e.g., `"write and run a python script that performs four basic arithmetic operations`), and watch the agent plan, delegate, execute, and self-correct autonomously!

---

## 🤝 Contributing

Contributions, feature requests, and bug reports are welcome! Feel free to open an issue or submit a pull request.

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.
