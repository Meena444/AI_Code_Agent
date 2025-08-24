# ai_coding_agent/cli.py
import typer
import re
from ai_coding_agent.llm import ask_llm
from ai_coding_agent.executor import run_code
from ai_coding_agent.project import get_project_context, get_dependencies
from ai_coding_agent import tools, project, safety, memory

app = typer.Typer()

# --- Utility function to clean LLM output ---
def extract_code(text: str) -> str:
    """Extract Python code from Markdown-style fenced blocks or fallback to raw text."""
    code_blocks = re.findall(r"```(?:python)?\n(.*?)```", text, re.DOTALL)
    if code_blocks:
        return "\n\n".join(code_blocks).strip()
    return text.strip()

# ------------------ AI Features ------------------
@app.command()
def generate(task: str):
    """Generate code for a given task."""
    code = extract_code(ask_llm(task))
    typer.echo("--- Generated Code ---")
    typer.echo(code)
    memory.add_event("generate", f"Task: {task}\nCode:\n{code}")


@app.command()
def run(task: str):
    """Generate and run code for a given task."""
    code = extract_code(ask_llm(task))
    typer.echo("--- Generated Code ---")
    typer.echo(code)
    result = run_code(code)
    typer.echo("--- Running Code ---")
    typer.echo(result)
    memory.add_event("run", f"Task: {task}\nResult:\n{result}")


@app.command()
def explain(file: str = typer.Argument(None, help="File to explain (if omitted, explain whole project)")):
    """Explain a given file, or the whole project if no file is given."""
    if file:
        with open(file, "r", encoding="utf-8") as f:
            source = f.read()
        context = f"Explain this file:\n\n{source}"
    else:
        files = get_project_context(".")
        context = "Explain the following project files:\n\n"
        for fn, content in files[:3]:  # limit to avoid overload
            context += f"### {fn}\n{content[:1000]}\n\n"
    explanation = ask_llm(context)
    typer.echo(explanation)
    memory.add_event("explain", explanation)



@app.command()
def modify(
    file: str,
    task: str,
    commit: bool = typer.Option(False, "--commit", "-c", help="Auto-commit changes"),
    run_tests: bool = typer.Option(True, "--run-tests/--no-run-tests", help="Run tests after modification"),
):
    """Ask AI to modify a file with safety checks + optional test validation."""
    with open(file, "r", encoding="utf-8") as f:
        source = f.read()

    new_code = ask_llm(
        f"Modify {file} as follows:\n{task}\n\nHere is the current code:\n{source}\n\n"
        "Return ONLY the full modified Python code, no explanations."
    )
    new_code = extract_code(new_code)

    if safety.confirm_overwrite(file, new_code):
        with open(file, "w", encoding="utf-8") as f:
            f.write(new_code)
        typer.echo(f"Changes applied to {file}")

        # Run syntax check
        if not safety.validate_python(file):
            typer.echo("⚠️ Reverting changes due to syntax error.")
            with open(file, "w", encoding="utf-8") as f:
                f.write(source)  # restore old code
            return

        # Run tests if requested
        if run_tests:
            if not safety.run_tests():
                typer.echo("❌ Tests failed. Reverting changes.")
                with open(file, "w", encoding="utf-8") as f:
                    f.write(source)
                return

        # Optional auto-commit
        if commit:
            try:
                from ai_coding_agent.tools import git_commit
                git_commit(f"AI modified {file} ({task})")
            except Exception as e:
                typer.echo(f"⚠️ Commit failed: {e}")

        # Save to memory
        memory.add_event("modify", f"File: {file}\nTask: {task}")


# ------------------ Tool Integration ------------------
@app.command()
def read(file: str):
    """Read and display a file."""
    content = tools.read_file(file)
    typer.echo(content)
    memory.add_event("read", f"File: {file}")


@app.command()
def write(file: str, content: str):
    """Write content to a file (overwrites existing)."""
    tools.write_file(file, content)
    typer.echo(f"Written to {file}")
    memory.add_event("write", f"File: {file}\nContent length: {len(content)}")


@app.command()
def search(pattern: str):
    """Search project files for a pattern."""
    results = tools.search_codebase(pattern)
    typer.echo(results)
    memory.add_event("search", f"Pattern: {pattern}\nResults:\n{results[:200]}...")


@app.command(name="git-status")
def git_status():
    """Show git status."""
    result = tools.git_status()
    typer.echo(result)
    memory.add_event("git-status", result)


@app.command(name="git-diff")
def git_diff():
    """Show git diff."""
    result = tools.git_diff()
    typer.echo(result)
    memory.add_event("git-diff", result[:300])


@app.command(name="git-commit")
def git_commit(message: str):
    """Commit changes with a message."""
    result = tools.git_commit(message)
    typer.echo(result)
    memory.add_event("git-commit", message)


@app.command(name="explain-project")
def explain_project():
    """Explain the whole project (all Python files)."""
    files = project.get_project_context(".")
    context = "Explain the following project files:\n\n"
    for fn, content in files[:5]:  # limit first 5 files to avoid overload
        context += f"### {fn}\n{content[:1200]}\n\n"
    explanation = ask_llm(context)
    typer.echo(explanation)
    memory.add_event("explain-project", explanation)


@app.command(name="deps")
def deps():
    """Show dependency imports across the project."""
    deps = get_dependencies(".")
    for file, imports in deps.items():
        typer.echo(f"\n📄 {file}")
        if imports:
            for imp in imports:
                typer.echo(f"   - {imp}")
        else:
            typer.echo("   (no imports found)")
    memory.add_event("deps", "Listed dependencies")


# ------------------ Memory Commands ------------------
@app.command()
def history(n: int = 5):
    """Show the last N memory events."""
    events = memory.get_recent(n)
    for e in events:
        typer.echo(f"[{e['timestamp']}] ({e['type']}) {e['content']}\n")

# ---------------- Memory Commands ---------------
@app.command(name="memory-show")
def memory_show(n: int = typer.Option(5, help="How many recent events to show")):
    """Show recent memory events."""
    events = memory.get_recent(n)
    if not events:
        typer.echo("🧠 Memory is empty.")
        return
    for ev in events:
        typer.echo(f"[{ev['timestamp']}] ({ev['type']}) {ev['content']}")


@app.command(name="memory-clear")
def memory_clear():
    """Clear all memory."""
    from pathlib import Path
    mem_file = Path(memory.MEMORY_FILE)
    if mem_file.exists():
        mem_file.unlink()
        typer.echo("🧠 Memory cleared.")
    else:
        typer.echo("🧠 No memory file to clear.")
