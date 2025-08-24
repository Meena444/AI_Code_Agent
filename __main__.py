import typer
from ai_coding_agent import __version__
from ai_coding_agent.cli import app
from ai_coding_agent.utils import setup_logging

def main():
    setup_logging()
    typer.echo(f"AI Coding Agent version {__version__}")
    app()

if __name__ == "__main__":
    main()
