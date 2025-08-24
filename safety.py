# ai_coding_agent/safety.py
import difflib
import subprocess
import typer

def confirm_overwrite(file: str, new_code: str) -> bool:
    """Ask user to confirm file overwrite by showing diff."""
    with open(file, "r", encoding="utf-8") as f:
        old_code = f.read()

    diff = difflib.unified_diff(
        old_code.splitlines(),
        new_code.splitlines(),
        fromfile=f"{file} (old)",
        tofile=f"{file} (new)",
        lineterm=""
    )
    diff_text = "\n".join(diff)
    typer.echo(diff_text if diff_text else "No changes detected.")
    return typer.confirm("Apply these changes?")

def validate_python(file: str) -> bool:
    """Check if Python file has syntax errors."""
    try:
        subprocess.run(
            ["python", "-m", "py_compile", file],
            check=True,
            capture_output=True,
            text=True,
        )
        return True
    except subprocess.CalledProcessError as e:
        typer.echo(f"Syntax error in {file}:\n{e.stderr}")
        return False

def run_tests() -> bool:
    """Run pytest if available, return True if all tests pass."""
    try:
        result = subprocess.run(
            ["pytest", "-q"],
            text=True,
            capture_output=True,
        )
        typer.echo(result.stdout)
        typer.echo(result.stderr)
        return result.returncode == 0
    except FileNotFoundError:
        typer.echo("pytest not found. Skipping tests.")
        return True
