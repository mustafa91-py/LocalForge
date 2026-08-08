import requests
from config import OLLAMA_URL

# Default Parameters and Model Options
DEFAULT_MAX_TOKENS = 1024 * 4
DEFAULT_CTX = 1024 * 16
DEFAULT_TEMPERATURE = 0.2
DEFAULT_NUM_GPU = 99
DEFAULT_NUM_THREAD = 8
DEFAULT_KEEP_ALIVE = 1

# Using Session speeds up connections
session = requests.Session()

def ask_model(model, prompt, role, max_tokens=DEFAULT_MAX_TOKENS, ctx=DEFAULT_CTX):
    print(f"\n\033[93m[{role} THINKING...]\033[0m")
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "keep_alive": DEFAULT_KEEP_ALIVE,
        "options": {
            "num_predict": max_tokens,
            "num_ctx": ctx,
            "temperature": DEFAULT_TEMPERATURE,
            "num_gpu": DEFAULT_NUM_GPU,
            "num_thread": DEFAULT_NUM_THREAD
        }
    }
    try:
        resp = session.post(OLLAMA_URL, json=payload).json()
        if "error" in resp:
            return f"[ERROR]: {resp['error']}"
        return resp.get("response", "").strip()
    except Exception as e:
        return f"[CONNECTION ERROR]: {str(e)}"