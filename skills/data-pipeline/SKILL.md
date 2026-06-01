---
name: data-pipeline
description: Standardized data collection pipeline using OpenCLI (100+ site adapters) and curl fallbacks. Use when collecting content from websites, monitoring hot topics, scraping structured data, or bypassing anti-scraping.
---

# Data Pipeline

## Primary tool: OpenCLI (v1.8.0 installed)

```bash
# 头条热榜 — public, no login
opencli toutiao hot

# 36氪快讯 — public
opencli 36kr news

# 36氪热榜 — public (may timeout, fallback to news)
opencli 36kr hot

# 知乎热榜 — needs cookie
opencli zhihu hot

# 知乎搜索 — needs cookie
opencli zhihu search <keywords>

# 小红书搜索 — needs cookie
opencli xiaohongshu search <keywords>

# B站热门 — public
opencli bilibili hot

# 微博热搜 — needs cookie
opencli weibo hot
```

## Source priority (prefer OpenCLI first)

| Source | OpenCLI | curl fallback |
|--------|---------|---------------|
| 头条热榜 | ✅ `opencli toutiao hot` | curl http://www.toutiao.com/hot-event/hot-board/ |
| 36氪 | ✅ `opencli 36kr news` | curl http://36kr.com/feed |
| 人民网文化 | ❌ not available | curl http://culture.people.com.cn/ + grep |
| 品橙旅游 | ❌ not available | curl https://www.pinchain.com/ + grep |
| 百度热搜 | ❌ not available | curl https://top.baidu.com/board?tab=realtime |

## OpenCLI output

OpenCLI returns structured YAML. Pipe through grep/head as needed:
```bash
opencli toutiao hot | head -30
opencli 36kr news | grep -i "文化\|AI\|非遗\|古镇"
```

## When OpenCLI times out (>15s)

Fallback to the legacy curl-based adapter scripts in ~/AppData/Local/hermes/skills/baize/content-automation-pipeline/scripts/source-adapter/
