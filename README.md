# realtime-vlm

Lightweight realtime demo app (FastAPI + WebSockets).

**Quick overview**

- **Purpose:** Run the FastAPI app locally with WebSocket support.
- **Main file:** `app.py`

**Requirements**

- Python 3.10+ (or your project's supported version)
- `uv` CLI manager (used for environment and run commands)

If you don't have `uv` installed, install it with your preferred tool. For example:

```powershell
pip install uv
```

(If your environment uses a different installer for `uv`, follow that tool's instructions.)

**Environment & dependency commands (using `uv`)**

- Add a dependency:

```powershell
uv add numpy
```

- Remove a dependency:

```powershell
uv remove numpy
```

- List installed dependencies:

```powershell
uv list
```

**Run the app**

Use `uv run` to execute commands inside the `uv`-managed environment. Examples for Windows PowerShell:

```powershell
uv run uvicorn app:app --reload --ws-ping-interval 20 --ws-ping-timeout 20

# Or, if your project defines a script/entrypoint, e.g. a FastAPI dev command:
uv run fastapi dev
```

Notes:

- Run the exact `uv` commands above from the project root (`.`) where `app.py` lives.
- The `--ws-ping-interval` and `--ws-ping-timeout` flags are passed to the server to keep WebSocket connections alive; adjust values if needed.

**Development workflow**

1. Add dependencies with `uv add <package>`.
2. Run the app with `uv run uvicorn app:app --reload` while developing.
3. Open `static/index.html` in the browser (or visit the server URL shown by Uvicorn).

**Troubleshooting**

- If `uv` is not found, confirm it's installed on the active Python environment and available on `PATH`.
- For PowerShell, when chaining commands on one line, use `;` to separate them. Example:

```powershell
uv add requests; uv run uvicorn app:app --reload
```

- If the server fails to start, examine the terminal output for missing dependencies or port conflicts.
