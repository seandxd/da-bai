# Venv Namespace Package Corruption Fix (aiohttp case)

## Session: 2026-05-30 — Environment health check & repair

## Original symptoms

- `hermes doctor` crashed with:
  ```
  AttributeError: module 'aiohttp' has no attribute 'ClientWebSocketResponse'
  ```
- `pip show aiohttp` → `Version: None`
- `pip list` showed `aiohttp None`
- Python `import aiohttp` → `__file__` was `None` (namespace package)
- ModuleSpec showed `origin=None, loader=None`
- `pip check` crashed with `ValueError: invalid literal for int() with base 10: ''`

## Root cause

Two dist-info directories existed for aiohttp:
1. `aiohttp-3.13.3.dist-info` — **broken**: no METADATA, no RECORD, only `licenses/`
2. `aiohttp-3.13.5.dist-info` — intact but shadowed

The broken 3.13.3 dist-info caused pip's metadata parser to fail (empty version string), and the **missing `__init__.py`** in the aiohttp package directory turned it into a namespace package (Python couldn't find the module entry point).

Note: the package .py files were all present — only `__init__.py` was missing. The actual cause of the deletion is unknown (possibly a failed pip upgrade).

## Fix applied

```bash
# 1. Remove broken dist-info
rm -rf "/c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Lib/site-packages/aiohttp-3.13.3.dist-info/"

# 2. pip install --force-reinstall failed because broken dist-info had no RECORD
#    → "error: uninstall-no-record-file"
#    → After manually removing the broken dist-info, force-reinstall worked:

pip install --force-reinstall aiohttp==3.13.5

# 3. Verify
pip show aiohttp           # → Version: 3.13.5
python -c "import aiohttp; print(aiohttp.__file__)"
# → C:\...\site-packages\aiohttp\__init__.py
python -c "from aiohttp import ClientWebSocketResponse; print('OK')"
# → OK
hermes doctor              # no longer crashes
```

## SQLite path resolution trap

When verifying Hermes state.db (`state.db` 186MB, 4282 sessions):
- MSYS `ls -lh` showed correct 186MB
- Python via MSYS path (`/c/Users/.../state.db`) → size=0, 0 tables
- Python via Windows path (`C:\Users\...\state.db`) → correct 18 tables

Fix: Always use Windows-style paths inside venv Python code.
