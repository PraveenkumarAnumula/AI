"""Setup check: prints the Python version and a 'Setup OK' message."""

import platform
import sys

from rich.console import Console
from rich.panel import Panel


def get_python_version() -> str:
    """Return the running Python version, e.g. '3.14.7'."""
    return platform.python_version()


def setup_ok() -> bool:
    """True if we are on Python 3.12+ and running inside a virtual environment."""
    in_venv = sys.prefix != sys.base_prefix
    return sys.version_info >= (3, 12) and in_venv


def main() -> None:
    console = Console()
    console.print(f"Python version: [bold cyan]{get_python_version()}[/]")
    console.print(f"Interpreter:    [dim]{sys.executable}[/]")
    if setup_ok():
        console.print(Panel.fit("[bold green]Setup OK[/] - happy learning!"))
    else:
        console.print(Panel.fit("[bold red]Setup problem[/] - is the .venv active?"))


if __name__ == "__main__":
    main()
