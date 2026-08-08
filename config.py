import os

OLLAMA_URL = "http://localhost:11434/api/generate"
ARCHITECT_MODEL = "gemma4:12b"
CODER_MODEL = "qwen2.5-coder:7b-instruct"

WORKSPACE = os.path.abspath(os.path.dirname(__file__))
DB_NAME = "agent_memory.db"
ENABLE_GIT_AUTO_COMMIT = False