import re
from config import ARCHITECT_MODEL, CODER_MODEL
from llm_service import ask_model
from db_manager import init_db, log_step, search_memory, learn_new
from tools import list_dir, read_file, delete_file, run_command, write_file, rollback_action
from prompts import ARCHITECT_SYSTEM_PROMPT, CODER_SYSTEM_PROMPT
import os
from config import WORKSPACE


TEMP_DIR = os.path.join(WORKSPACE, "temp")
os.makedirs(TEMP_DIR, exist_ok=True)

def robust_parse(text):
    """Robust XML/Markdown Parser."""
    clean_text = re.sub(r"```(?:python|py|xml)?\n?|```", "", text)

    def extract(tag):
        match = re.search(rf"<{tag}>(.*?)</{tag}>", clean_text, re.DOTALL | re.IGNORECASE)
        return match.group(1).strip() if match else ""

    return {
        "logic": extract("LOGIC"),
        "thought": extract("THOUGHT"),
        "command": extract("COMMAND").upper(),
        "param": extract("PARAM"),
        "instruction": extract("INSTRUCTION")
    }


def delegate_to_coder(filename, instruction):
    print(f"\n\033[96m[CODER WORKING]\033[0m -> {filename}")
    current_code = read_file(filename)
    if "ERROR" in current_code: current_code = "# Code could not be retrieved."

    prompt = CODER_SYSTEM_PROMPT.format(instruction=instruction, filename=filename, current_code=current_code)
    response = ask_model(CODER_MODEL, prompt, "CODER", max_tokens=4096)

    code_match = re.search(r"```(?:python|py)?\n(.*?)\n```", response, re.DOTALL)
    clean_code = code_match.group(1).strip() if code_match else response.replace("```", "").strip()
    return write_file(filename, clean_code)


def run_agent():
    init_db()
    print("=" * 60 + "\n🚀 ADVANCED SECURE SYSTEM INITIALIZED\n" + "=" * 60)
    user_goal = input("\033[92mWhat would you like to do?\033[0m\n> ")

    memory_buffer = []
    recent_actions = []
    step = 1
    while step <= 50:
        print(f"\n--- STEP {step} ---")
        if len(memory_buffer) > 4: memory_buffer = memory_buffer[-4:]

        context = f"{ARCHITECT_SYSTEM_PROMPT}\n\nUSER GOAL: {user_goal}\n" + "\n".join(memory_buffer)
        response = ask_model(ARCHITECT_MODEL, context, "ARCHITECT (Gemma)", max_tokens=2048)

        parsed = robust_parse(response)
        c_logic, c_thought, c_cmd, c_param, c_instr = parsed["logic"], parsed["thought"], parsed["command"], parsed[
            "param"], parsed["instruction"]

        print(f"\033[93mLOGIC:\033[0m {c_logic}")
        print(f"\033[94mTHOUGHT:\033[0m {c_thought}")

        # Loop Detection
        current_action = f"{c_cmd}:{c_param}"
        if len(recent_actions) > 0 and current_action in recent_actions[-3:]:
            print("\033[91m⚠️ LOOP DETECTED! Changing strategy...\033[0m")
            response += "\n[SYSTEM WARNING]: You are repeating the same action, please try a different approach."

        result = ""
        if not c_cmd:
            result = "ERROR: Invalid command format."
        elif c_cmd == "DONE":
            log_step(step, c_logic, c_thought, f"{c_cmd} {c_param}", "TASK COMPLETED")
            print("\n\033[92m🎉 TASK SUCCESSFULLY COMPLETED!\033[0m")
            break
        elif c_cmd == "LIST":
            result = list_dir()
        elif c_cmd == "READ":
            result = read_file(c_param)
        elif c_cmd == "DELETE":
            result = delete_file(c_param)
        elif c_cmd == "CMD":
            result = run_command(c_param)
        elif c_cmd == "SEARCH_MEMORY":
            result = search_memory(c_param)
        elif c_cmd == "LEARN":
            result = learn_new(c_param, c_instr)
        elif c_cmd == "ROLLBACK":
            result = rollback_action()
        elif c_cmd == "DELEGATE":
            result = delegate_to_coder(c_param, c_instr) if c_param and c_instr else "ERROR: Missing parameter."
        else:
            result = f"ERROR: Invalid command ({c_cmd})"

        print(f"\033[92mSYSTEM OUTPUT:\033[0m\n{result}")
        log_step(step, c_logic, c_thought, f"{c_cmd} {c_param}", result)

        recent_actions.append(current_action)
        memory_buffer.append(f"\nSTEP {step}:\n\nPrompt: {response}\nOutput: {result}")
        step += 1


if __name__ == "__main__":
    run_agent()