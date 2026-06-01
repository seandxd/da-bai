---
name: git-workflow
description: Standardized GitHub backup and version control workflow. Use when backing up project files, pushing to GitHub, managing branches, or resolving git authentication issues.
---

# Git Workflow

## GitHub backup (seandxd/baize-assets)

```bash
# Git is behind proxy (直连不通)
git -c http.proxy=127.0.0.1:7897 -c https.proxy=127.0.0.1:7897 <command>

# Daily backup (runs via cron at 3 AM)
```

## Common commands

```bash
# Status
git status

# Add and commit
git add -A
git commit -m "description"

# Push (with proxy)
git -c http.proxy=127.0.0.1:7897 -c https.proxy=127.0.0.1:7897 push

# Pull (with proxy)
git -c http.proxy=127.0.0.1:7897 -c https.proxy=127.0.0.1:7897 pull
```

## Credentials

Stored in ~/.git-credentials (HTTPS with PAT). No need to re-authenticate.
