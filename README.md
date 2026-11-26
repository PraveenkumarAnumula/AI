# Python AI Lab

My learning workspace: core Python → data → ML → Generative AI, RAG and agents.

## Cheat sheet (Windows / PowerShell)

### Activate the virtual environment
```powershell
.venv\Scripts\Activate.ps1      # prompt then shows (python-ai-lab)
deactivate                      # to leave it
```
VS Code activates it automatically in new terminals.
If PowerShell blocks the script, run this **once**:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

> Tip: with `uv run ...` you don't need to activate anything. uv uses `.venv` for you.

### Add / remove packages
```powershell
uv add scikit-learn          # add a package (updates pyproject.toml + uv.lock)
uv add --dev mypy            # add a dev-only tool
uv remove scikit-learn       # remove it
uv sync                      # re-create .venv exactly from uv.lock (e.g. on a new PC)
uv sync --extra genai        # install the GenAI group when you reach 07_genai
```

### Run things
```powershell
uv run python 01_python_basics/hello.py     # run a file  (or press F5 in VS Code)
uv run python -m pytest                     # run tests   (or the Testing panel in VS Code)
uv run ruff check .                         # lint
uv run ruff check . --fix                   # lint and auto-fix
uv run ruff format .                        # format (VS Code also does this on save)
```

> **Why `python -m pytest`?** On this PC, Windows security blocks the `pytest.exe`
> launcher ("Access is denied"). `python -m pytest` runs the exact same tool
> through Python and isn't affected. Use `python -m <tool>` whenever a tool's
> `.exe` gets blocked like this.

### Use the .venv kernel in Jupyter notebooks
1. Open a `.ipynb` file in VS Code (try `notebooks/00_test.ipynb`).
2. Click **Select Kernel** (top-right) → **Python Environments** → **.venv**.
3. Run a cell. If `.venv` isn't listed, run *Python: Select Interpreter* from the
   Command Palette (Ctrl+Shift+P), pick `.venv`, and reload the window.

Browser Jupyter instead: `uv run jupyter lab`

### API keys (for later)
```powershell
Copy-Item .env.example .env     # then edit .env. It is git-ignored, never commit it.
```
In code: `from utils.config import require_env` → `require_env("ANTHROPIC_API_KEY")`

## Suggested learning order

| Step | Folder | Focus |
|------|--------|-------|
| 1 | `01_python_basics/` | variables, types, control flow, functions |
| 2 | `02_data_structures/` | lists, dicts, sets, tuples, comprehensions |
| 3 | `03_oop/` | classes, inheritance, dataclasses |
| 4 | `04_advanced_python/` | errors, typing, decorators, generators, async |
| 5 | `05_data_handling/` | files, JSON, CSV, numpy, pandas |
| 6 | `projects/` | build a mini project to lock it all in |
| 7 | `06_ml_basics/` | scikit-learn fundamentals |
| 8 | `07_genai/` | LLM APIs, prompts, embeddings (`uv sync --extra genai`) |
| 9 | `08_rag_agents/` | RAG, vector DBs, agents |

Use `notebooks/` for experiments at any stage, and write a test in `tests/` whenever
you build something you want to trust.

## Layout
```
01_python_basics/ … 08_rag_agents/   topic folders (README + starter example each)
notebooks/    Jupyter experiments
projects/     mini projects
tests/        pytest tests
data/         sample data (contents git-ignored)
utils/        shared helpers (config.py loads .env)
.vscode/      editor settings, extension list, F5 debug config
```
