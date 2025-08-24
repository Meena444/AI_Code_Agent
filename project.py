# ai_coding_agent/project.py
import os

def get_project_context(path="."):
    """
    Load context of all project Python files (excluding venv/ and .git/).
    Returns a list of (filepath, content).
    """
    files = []
    for root, _, filenames in os.walk(path):
        # Skip unnecessary dirs
        if any(skip in root for skip in ("venv", ".git", "__pycache__")):
            continue

        for fn in filenames:
            if fn.endswith(".py"):
                full_path = os.path.join(root, fn)
                try:
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        files.append((full_path, f.read()))
                except Exception as e:
                    files.append((full_path, f"[Error reading file: {e}]"))

    return files


def get_dependencies(path="."):
    """
    Scan project files and return a dictionary of dependencies:
    {file: [imports]}
    """
    deps = {}
    for root, _, filenames in os.walk(path):
        if any(skip in root for skip in ("venv", ".git", "__pycache__")):
            continue

        for fn in filenames:
            if fn.endswith(".py"):
                full_path = os.path.join(root, fn)
                imports = []
                try:
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        for line in f:
                            line = line.strip()
                            if line.startswith("import ") or line.startswith("from "):
                                imports.append(line)
                except Exception:
                    pass
                deps[full_path] = imports
    return deps
