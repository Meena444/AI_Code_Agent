# ai_coding_agent/executor.py
import subprocess
import tempfile
import re

def extract_code(response: str) -> str:
    """
    Extract Python code blocks from an LLM response.
    Falls back to the full response if no code fences are found.
    """
    match = re.search(r"```(?:python)?\n(.*?)```", response, re.DOTALL)
    if match:
        return match.group(1).strip()
    return response.strip()

def run_code(code: str) -> str:
    """
    Write code to a temp file and execute it safely.
    """
    code = extract_code(code)  # ✅ only run actual Python code

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
        file_path = f.name

    try:
        result = subprocess.run(
            ["python", file_path],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout or result.stderr
    except Exception as e:
        return f"Error running code: {e}"
