import os
import subprocess
import hashlib
from config import WORKSPACE, ENABLE_GIT_AUTO_COMMIT
from db_manager import get_file_cache, set_file_cache


def safe_path(filename):
    """
    PATH TRAVERSAL PROTECTION & TEMP ROUTING:
    Prevents escaping the WORKSPACE while allowing the 'temp/' subdirectory
    and automatically routing temporary Python scripts into 'temp/' to keep the root clean.
    """
    # Core system files that must never be placed in temp/
    core_files = ["main.py", "config.py", "tools.py", "db_manager.py", "llm_service.py"]

    # If the file is a Python script and not a core file, automatically route it to temp/
    if filename.endswith(".py") and filename not in core_files:
        if not filename.startswith("temp/") and not filename.startswith("temp\\"):
            filename = os.path.join("temp", filename)

    # Security check to ensure it stays within WORKSPACE (allows subdirectories like temp/)
    clean_filename = filename.lstrip("/\\")
    target_path = os.path.abspath(os.path.join(WORKSPACE, clean_filename))

    if not target_path.startswith(os.path.abspath(WORKSPACE)):
        return f"ERROR: Security violation! Access to '{filename}' denied."
    return target_path


def git_commit_step(message):
    """Automatically commits on every successful action if enabled."""
    if not ENABLE_GIT_AUTO_COMMIT:
        return "Git Commit Disabled"

    try:
        status_res = subprocess.run("git status --porcelain", shell=True, cwd=WORKSPACE, capture_output=True, text=True)
        if not status_res.stdout.strip():
            return "Git Commit Skipped (No changes detected)"

        subprocess.run("git add .", shell=True, cwd=WORKSPACE, check=True, capture_output=True)
        res = subprocess.run(f'git commit -m "{message}"', shell=True, cwd=WORKSPACE, capture_output=True, text=True)

        if res.returncode != 0:
            return f"Git Commit Failed: {res.stderr.strip()}"

        return "Git Commit Successful"
    except Exception as e:
        return f"Git Commit Error: {str(e)}"


def rollback_action():
    """Reverts to the previous commit in case of an error."""
    try:
        subprocess.run("git reset --hard HEAD^", shell=True, cwd=WORKSPACE, check=True, capture_output=True)
        return "SUCCESS: Last action canceled and reverted to the previous stable version."
    except Exception as e:
        return f"ERROR: Rollback failed: {str(e)}"


def list_dir():
    """Lists directory structure recursively within the workspace."""
    tree = []
    for root, dirs, files in os.walk(WORKSPACE):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
        rel = os.path.relpath(root, WORKSPACE)
        tree.append(f"📁 {rel}/")
        for f in files:
            if not f.endswith('.db'):
                tree.append(f"   📄 {f}")
    return "\n".join(tree)


def delete_file(filename):
    """Safely deletes a file from the workspace."""
    path = safe_path(filename)
    if "ERROR" in path: return path
    if not os.path.exists(path): return f"ERROR: {filename} not found."
    os.remove(path)
    git_commit_step(f"Deleted file: {filename}")
    return f"SUCCESS: {filename} deleted."


def run_command(cmd):
    """Executes terminal commands inside the workspace environment."""
    print(f"\033[95m[TERMINAL]\033[0m {cmd}")
    try:
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8', errors='ignore',
                             cwd=WORKSPACE, timeout=120)
        output = res.stdout + res.stderr
        if res.returncode == 0:
            git_commit_step(f"Executed success: {cmd}")
        return output if output else "Command executed successfully."
    except Exception as e:
        return f"ERROR: {str(e)}"


def get_file_hash(filepath):
    """Calculates the MD5 hash of a given file for cache validation."""
    hasher = hashlib.md5()
    try:
        with open(filepath, 'rb') as f:
            hasher.update(f.read())
        return hasher.hexdigest()
    except:
        return None


def read_file(filename):
    """Reads file contents with caching support."""
    path = safe_path(filename)
    if "ERROR" in path: return path

    if not os.path.exists(path):
        return "ERROR: File does not exist yet."

    current_hash = get_file_hash(path)
    cached_content = get_file_cache(filename, current_hash)
    if cached_content:
        return cached_content

    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    set_file_cache(filename, current_hash, content)
    return content


def write_file(filename, content):
    """Writes content to a file, handles directory creation, and triggers git commit."""
    path = safe_path(filename)
    if "ERROR" in path: return path

    # Ensure the destination directory (e.g., temp/) exists
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    new_hash = get_file_hash(path)
    if new_hash:
        set_file_cache(filename, new_hash, content)
    git_commit_step(f"Updated file: {filename}")
    return f"SUCCESS: {filename} written."