# bb-browser + WebClaw + Chrome CDP 工具链

本文件记录 bb-browser、WebClaw 和 Chrome CDP 的安装路径、配置参数、保活机制和常见问题。

---

## 已安装的工具

| 工具 | 版本 | 路径 | License |
|------|------|------|---------|
| **bb-browser** | v0.11.3 | npx缓存：`/opt/data/home/.npm/_npx/c460d85eccbda99e/node_modules/.bin/bb-browser` | MIT（免费开源） |
| **WebClaw** | v0.5.6 | `/opt/data/bin/webclaw` | 已安装 |
| **Chrome headless shell** | v147 | `/opt/hermes/.playwright/chromium_headless_shell-1217/chrome-headless-shell-linux64/chrome-headless-shell` | Playwright内置 |

---

## 服务架构

```
AI Agent (Hermes)
    │ CLI
    ▼
bb-browser CLI ──HTTP──▶ Daemon (port 19824)
                              │
                          CDP WebSocket
                              │
                              ▼
                    Chrome headless shell (port 19825)
                              │
                     Hermes browser tools (Browserbase)
```

## 启动方式

### 手动启动
```bash
# Step 1: 启动 Chrome CDP
/opt/hermes/.playwright/chromium_headless_shell-1217/chrome-headless-shell-linux64/chrome-headless-shell \
  --remote-debugging-port=19825 \
  --no-sandbox --disable-gpu --headless \
  --disable-dev-shm-usage \
  --user-data-dir=/tmp/chrome-bb-data \
  2>/tmp/chrome-bb.log &

# Step 2: 启动 bb-browser daemon
/opt/data/home/.npm/_npx/c460d85eccbda99e/node_modules/.bin/bb-browser daemon &

# Step 3: 开一个标签页让 daemon 有目标
/opt/data/home/.npm/_npx/c460d85eccbda99e/node_modules/.bin/bb-browser tab new
```

### 启动脚本
```bash
bash /opt/data/bin/start-bb-services.sh
```

### 保活机制
cronjob `bb-browser-heartbeat`（每5分钟运行一次）：
```yaml
name: bb-browser-heartbeat
schedule: every 5m
deliver: local
enabled_toolsets: [terminal]
prompt: |
  Check if bb-browser services are running.
  Run: bash /opt/data/bin/start-bb-services.sh
  No need to report back, just run it silently.
```

---

## bb-browser 调用方式

### 直接调用（通过 npx 缓存完整路径）
```bash
/opt/data/home/.npm/_npx/c460d85eccbda99e/node_modules/.bin/bb-browser site toutiao/hot --json
/opt/data/home/.npm/_npx/c460d85eccbda99e/node_modules/.bin/bb-browser site 36kr/newsflash --json --jq '.data.items[:5]'
```

### 通过 wrapper 脚本
```bash
python3 /opt/data/bin/bb_wrapper.py site toutiao/hot
python3 /opt/data/bin/bb_wrapper.py hotspot    # 一键拉所有热榜
```

---

## 已验证的适配器（可直接用，无需登录）

| 适配器 | 命令 | 返回数据 |
|--------|------|---------|
| 今日头条热榜 | `site toutiao/hot --json` | rank, title, hot_value, url |
| 36氪快讯 | `site 36kr/newsflash --json` | rank, title, description, timestamp, url |

## 需要登录的适配器（浏览器登录后可用）

知乎、微博、小红书、B站、Twitter/X、BOSS直聘 等（参见 `bb-browser site list` 完整列表）。

---

## WebClaw 调用方式

```bash
# 查看所有垂直提取器
/opt/data/bin/webclaw extractors

# 提取结构化内容（28个平台）
/opt/data/bin/webclaw vertical github_repo <url>
/opt/data/bin/webclaw vertical dev_to <url>
/opt/data/bin/webclaw vertical arxiv <url>

# 通用内容提取
/opt/data/bin/webclaw --format markdown <url>
/opt/data/bin/webclaw --format json <url>
```

---

## 工具使用优先级

| 场景 | 首选 | 次选 | 兜底 |
|------|------|------|------|
| 获取平台结构化数据（热榜/搜索结果） | bb-browser site adapter | — | browser_console + JS eval |
| 通用网页搜索 | Hermes browser (navigate/click) | bb-browser google/search | WebClaw + curl |
| 提取已知站点的结构化内容 | WebClaw vertical extractor | browser_console + JS | — |
| 浏览器交互操作（点击/填写/截图） | Hermes browser tools | bb-browser CLI | Playwright 直接调用 |
| 批量化网页操作 | bb-browser CLI | — | 自定义 Playwright 脚本 |

---

## 常见问题

1. **daemon 连接失败（"No page target found"）**：daemon 启动后需要先 `tab new` 开一个标签页，否则没有页面目标可用。
2. **Chrome 启动失败**：确保没有残留的 Chrome 进程（`pkill -f chrome-headless-shell`），然后重新运行启动脚本。
3. **bb-browser 命令超时**：通常是因为 daemon 还没就绪或 Chrome CDP 端口被占用。先检查服务状态，再重试。
4. **WebClaw 返回空内容**：目标页面可能是动态渲染的，WebClaw 只处理静态 HTML。改用 Hermes browser 工具。
