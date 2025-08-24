# ai_coding_agent/tools.py
import os
import subprocess

def read_file(filepath: str) -> str:
    """Read and return the contents of a file."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"❌ File not found: {filepath}"
    except Exception as e:
        return f"⚠️ Error reading {filepath}: {e}"

def write_file(filepath: str, content: str) -> str:
    """Write content to a file (overwrites existing)."""
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"✅ Successfully wrote to {filepath}"
    except Exception as e:
        return f"⚠️ Error writing to {filepath}: {e}"

def search_codebase(pattern: str, path=".", extensions=(".py",)) -> str:
    """
    Search all files in the codebase for a pattern.
    Default: only Python files.
    """
    results = []
    for root, _, files in os.walk(path):
        for file in files:
            if file.endswith(extensions):
                full_path = os.path.join(root, file)
                try:
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        for i, line in enumerate(f, 1):
                            if pattern in line:
                                results.append(f"{full_path}:{i}: {line.strip()}")
                except Exception as e:
                    results.append(f"[Error reading {full_path}: {e}]")
    return "\n".join(results) if results else "🔍 No matches found."

def git_status() -> str:
    """Return git status output."""
    return subprocess.getoutput("git status")

def git_diff() -> str:
    """Return git diff output safely decoded for Windows."""
    result = subprocess.run(
        ["git", "diff"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    return result.stdout.decode("utf-8", errors="ignore") or "No differences."

def git_commit(message: str) -> str:
    """Commit changes with a message, only if changes exist."""
    status = subprocess.getoutput("git status --porcelain")
    if not status.strip():
        return "⚠️ No changes to commit."
    try:
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(["git", "commit", "-m", message], check=True)
        return f"✅ Changes committed with message: '{message}'"
    except subprocess.CalledProcessError as e:
        return f"❌ Git commit failed: {e}"
