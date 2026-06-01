---
name: debug-hermes
description: Systematic debugging for the Hermes Agent Windows environment. Use when troubleshooting TUI, Gateway, Python path issues, websocket errors, cron failures, or any Hermes infrastructure problem.
---

# Debug Hermes Agent (Windows)

## First-response procedure (run these first)

When diagnosing any Hermes issue, start with:

```bash
# 1. Basic system health
hermes status
hermes doctor                    # may crash if packages corrupt — if so, skip to #3

# 2. Python venv package integrity
pip list 2>&1                    # look for packages showing "None" as version
pip check 2>&1                   # find dependency conflicts

# 3. Python import test (target suspected broken packages)
/c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe -c "
import <suspected_package>
print(f'__file__: {__file__}')   # None = namespace package = missing __init__.py
"

# 4. dist-info directory audit — find duplicates
ls -la /c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Lib/site-packages/ | grep "\.dist-info$"

# 5. State DB size (large → slow queries)
ls -lh /c/Users/seanjob/AppData/Local/hermes/state.db

# 6. Gateway state freshness
cat /c/Users/seanjob/.hermes/gateway_state.json | python -m json.tool

# 7. Disk space — C drive
df -h / /c
du -sh /c/Users/seanjob/AppData/Local/Temp
```

## Path conventions in this skill

All paths use MSYS notation (`/c/Users/...`). When invoking Python via the venv for diagnostics, **use Windows-style paths** (`C:\Users\...`) inside Python code — MSYS path translation does not apply inside the venv Python, and SQLite databases will read as empty/0-size if you pass `/c/Users/...` paths. See section 8 for details.

## Common issue patterns

### 1. Python stdout empty (git-bash encoding)

**Symptom**: `python3 -c "print('中文')"` returns empty output
**Root cause**: git-bash (MSYS) code page incompatibility with UTF-8 stdout
**Fix**: Write to file then read, or use Python scripts from execute_code (uses Hermes venv)

```bash
# ❌ Won't work
python3 -c "print('中文')"

# ✅ Will work
python3 myscript.py > /tmp/output.txt
cat /tmp/output.txt

# ✅ Use execute_code tool instead of terminal for Python
```

### 2. Gateway websocket failure

**Symptom**: `No module named 'websockets.version'` after restart
**Fix**:
```bash
cd ~/AppData/Local/hermes/hermes-agent
rm -rf venv/Lib/site-packages/websockets/
venv/Scripts/python -m pip install websockets
```

### 3. Cron skips a day

**Symptom**: Scheduled cronjob didn't run on expected day
**Fix**: After updating schedule, manually `cronjob action=run` once

### 3b. Cron `action=run` schedules, does not execute immediately

**Symptom**: Running `cronjob action=run` on a job sets `next_run_at` to a near-future time but `last_status` / `last_run_at` don't update, and no new output file appears.

**Explanation**: This is by design — `action=run` schedules the job for the next available tick, it doesn't execute inline. The output file appears after the scheduler tick fires. This means you cannot get immediate feedback on a job by calling `run` — you need to wait for the tick or check the next scheduled run.

### 3c. no_agent cron script fails on Windows with exit code 127

**Symptom**: A no_agent cron job with `script: run_trend_radar.sh` fails with exit code 127, even though the script runs fine when executed manually from the terminal.

**Root cause**: The cron scheduler runs `.sh`/`.bash` scripts via `bash <script>`. On Windows, git-bash may not be in PATH when the cron subprocess spawns, causing bash itself to not be found (exit 127 = command not found).

**Fix**: Replace the `.sh` wrapper with a `.py` wrapper that calls the target Python/script using Windows-native paths with `os.path.join` and `os.environ.get('LOCALAPPDATA', ...)`. The cron scheduler runs `.py` scripts via the Hermes venv Python (which is always available):

```python
#!/usr/bin/env python3
"""Cron-compatible Python wrapper — no bash dependency"""
import subprocess, sys, os

python_path = os.path.join(
    os.environ.get("LOCALAPPDATA", "C:\\Users\\seanjob\\AppData\\Local"),
    "Programs", "Python", "Python311", "python.exe"
)
target_script = os.path.join(
    os.environ.get("LOCALAPPDATA", "C:\\Users\\seanjob\\AppData\\Local"),
    "hermes", "scripts", "trend_radar.py"
)

result = subprocess.run(
    [python_path, target_script],
    capture_output=True, text=True, timeout=120,
    creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)
)
if result.stdout: print(result.stdout)
if result.stderr: print(result.stderr, file=sys.stderr)
sys.exit(result.returncode)
```

**Key details**:
- Use `os.path.join(LOCALAPPDATA, ...)` for Windows-native paths — MSYS-style `/c/Users/...` paths don't work in subprocess.CreateProcess
- Use `LOCALAPPDATA` env var (maps to `C:\Users\<user>\AppData\Local`)
- The `.py` extension triggers the cron scheduler to use the Hermes venv Python, bypassing the bash PATH issue
- After updating the `script:` field in the cron job, verify with `cronjob action=run` + check output directory after the next tick

### 4. SSL cert expiry

**Check**: `ssh -i ~/.ssh/id_hermes root@47.93.89.1 "certbot certificates"`
**Renew**: Auto-renewal is configured; if it fails, run manually:
```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 "systemctl stop nginx && certbot renew && systemctl start nginx"
```

### 5. Aliyun server 403 on new files

**Symptom**: Nginx returns 403 after deploying static files
**Fix**: `ssh ... "chmod 644 <path> && restorecon <path>"`

---

### 6. Python venv package corruption (namespace package)

**Symptom**: `hermes doctor` crashes with `AttributeError: module 'aiohttp' has no attribute 'ClientWebSocketResponse'`; `pip show <pkg>` shows version `None`; Python `__file__` is `None` for the package.

**Root cause**: A package's `__init__.py` went missing, turning it into a namespace package. Often caused by duplicate dist-info directories — one broken (missing METADATA, RECORD) that blocks pip from reading the correct version.

**Diagnosis**:
```bash
# Check for version anomalies
pip list 2>&1 | grep "None"

# Check for duplicate dist-info dirs (one should be incomplete)
ls -la /c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Lib/site-packages/<pkg>-*.dist-info/

# Verify __init__.py exists
ls -la /c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Lib/site-packages/<pkg>/__init__.py

# Check Python import spec
/c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe -c "
import importlib.util
spec = importlib.util.find_spec('<pkg>')
print(f'origin={spec.origin}')  # None = broken
print(f'loader={spec.loader}')  # None = broken
"
```

**Fix**:
1. Remove the broken dist-info (the one missing METADATA / RECORD):
   ```bash
   rm -rf "/c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Lib/site-packages/<pkg>-<broken-version>.dist-info/"
   ```
2. Force-reinstall the package:
   ```bash
   pip install --force-reinstall <pkg>==<correct-version>
   ```
3. Verify:
   ```bash
   pip show <pkg>           # should show correct version
   python -c "import <pkg>; print(__file__)"  # should show __init__.py path
   hermes doctor             # should no longer crash
   ```

**Pitfall — `pip install --force-reinstall` fails with `uninstall-no-record-file`:**

If the broken dist-info is missing its `RECORD` file, pip refuses to uninstall:
```
error: uninstall-no-record-file
× Cannot uninstall aiohttp None
╰─> The package's contents are unknown: no RECORD file was found.
```

**Fix:** Remove the broken dist-info manually first (step 1 above), then install fresh:
```bash
rm -rf "/c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Lib/site-packages/<pkg>-<broken-version>.dist-info/"
pip install <pkg>==<correct-version>
```

If `pip install` fails because the broken dist-info caused `pip list` to report version `None` for that package, use `--ignore-installed` to bypass pip's integrity check:
```bash
pip install --ignore-installed --no-deps <pkg>==<correct-version>
```

---

### 8. pydantic_core `__version__` import error after hermes update

**Symptom**: After `hermes update` (which restarts the gateway), LLM-agent cron jobs fail with:
```
RuntimeError: Failed to initialize OpenAI client:
  cannot import name '__version__' from 'pydantic_core' (unknown location)
```

All cron jobs that require an LLM (agent mode) fail; no_agent script-only jobs work fine.

**Root cause**: `hermes update` installs new package versions and restarts the gateway. `pydantic_core` is a C extension (`.pyd` binary file). On Windows, the 5MB `.pyd` file can be **partially installed** during the upgrade — the file exists but the C symbols aren't fully resolved. Child processes spawned by the cron scheduler then fail to import `__version__` from the incomplete binary.

**Fix — force reinstall the C extension:**
```bash
/c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe \
  -m pip install --force-reinstall pydantic==2.13.4
```

**Verify:**
```bash
/c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe -c "
from pydantic_core import __version__
print('pydantic_core:', __version__)
import openai
from openai import OpenAI
c = OpenAI(api_key='test')
print('OpenAI client init OK')
"
```

**Why wait is not the answer**: The issue can persist for hours. Force reinstall downloads a fresh `.pyd` binary and installs it atomically, fixing the issue immediately.

### 7. MSYS / Python SQLite path resolution trap

**Root cause**: When Python runs under MSYS (git-bash), MSYS-style paths like `/c/Users/seanjob/AppData/Local/hermes/state.db` may resolve differently inside the venv Python than they do in bash. The venv Python is a native Windows Python — it doesn't participate in MSYS path translation. A `/c/Users/...` path can end up pointing to nothing (no file) or to a different location.

**Diagnosis**: Use both path conventions to compare:
```bash
# MSYS shows the file
ls -lh /c/Users/seanjob/AppData/Local/hermes/state.db

# Python's os.path sees it differently — use Windows path
python -c "import os; print(os.path.getsize(r'C:\Users\seanjob\AppData\Local\hermes\state.db'))"
```

**Fix**: Always pass Windows-style paths (`C:\Users\...`) inside Python code when running from the venv. For MSYS commands, use MSYS paths (`/c/Users/...`).

**Pattern**:
```bash
# ✅ Rely on MSYS paths in bash / ls / pip commands
ls -lh /c/Users/seanjob/AppData/Local/hermes/state.db

# ✅ Use Windows paths inside Python strings
/c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe -c "
import sqlite3
conn = sqlite3.connect(r'C:\Users\seanjob\AppData\Local\hermes\state.db')
# ... work with the database ...
"
```


---

## 失败模式与兜底树

| 失败现象 | 触发条件 | 一线修复 | 仍失败兜底 |
|:---------|:---------|:---------|:----------|
| 日志级别不够 | 问题定位需要debug日志但当前是info | 临时启用debug级别 | 从error日志反向推理 |
| TUI崩溃 | Hermes TUI渲染异常 | 重启TUI | 降级到CLI模式 |

## 反例黑名单

| 行为 | 为什么不行 | 替代做法 |
|:-----|:----------|:---------|
| ❌ 跳步骤直接改配置 | 没定位根源就改 | 先走4Phase排查再动手 |
