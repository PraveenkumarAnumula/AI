# Python Virtual Environments

A virtual environment is a private folder of Python packages for one project.
Without one, every project on your computer shares the same packages, so
upgrading a library for one project can break another.

## Creating one

The standard library includes `venv`: running `python -m venv .venv` creates a
`.venv` folder containing its own Python interpreter and package directory.
Newer tools such as `uv` create the environment automatically when you run
`uv sync` or `uv add <package>`.

## Activating it

On Windows PowerShell you activate it with `.venv\Scripts\Activate.ps1`; on
macOS and Linux with `source .venv/bin/activate`. Once active, `python` and
`pip` refer to the environment instead of the system installation. Tools like
`uv run` skip this step by using the environment directly.

## Recording dependencies

Projects list their dependencies in `pyproject.toml`. A lock file such as
`uv.lock` records the exact version of every package, so a teammate (or your
other computer) can recreate an identical environment.

## Good habits

- Create one environment per project and keep it inside the project folder.
- Never commit the `.venv` folder to Git; commit `pyproject.toml` and the lock
  file instead.
- If an environment gets into a bad state, delete it and recreate it; it is
  disposable.
