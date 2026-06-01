---
name: opencli-collector
description: 将 OpenCLI (22K⭐) 集成到白泽侦察兵采集链。已在本机安装 v1.8.0。提供 100+ 网站的确定性结构化数据采集。
trigger: 数据采集、热点监测、内容搜索、反爬绕过
version: 1.0.0
author: Baize-ZaoWu
---

# OpenCLI 采集器

## 概述

OpenCLI 是本机已安装的开源工具（GitHub: jackwener/OpenCLI, 22K⭐），将 100+ 网站转为结构化 CLI 命令。白泽侦察兵用它替代 curl/反爬绕过的旧方案。

## 已覆盖的白泽核心源（实测结果）

| 源 | 命令 | 登录 | 实测 | 说明 |
|:---|:-----|:----:|:----:|:-----|
| 头条热榜 | `opencli toutiao hot` | ❌ | ✅ 稳定 | 结构化YAML：rank, title, hot_value, url |
| 36氪快讯 | `opencli 36kr news` | ❌ | ✅ 稳定 | 结构化YAML：rank, title, summary, date, url |
| 36氪热榜 | `opencli 36kr hot` | ❌ | ⚠️ 超时 | 超时时fallback到旧curl RSS方案 |
| 知乎热榜 | `opencli zhihu hot` | ✅ | 未测 | 需要Chrome Bridge登录态 |
| 知乎搜索 | `opencli zhihu search <词>` | ✅ | 未测 | — |
| 小红书搜索 | `opencli xiaohongshu search <词>` | ✅ | 未测 | — |
| B站热门 | `opencli bilibili hot` | ❌ | 未测 | 公开源，推荐优先使用 |

## 替换侦察兵采集链

### 头条（旧→新）
```bash
# ❌ 旧：curl + 反爬绕过（常失败）
# ✅ 新：opencli，稳定结构化
opencli toutiao hot
```

### 36氪（旧→新）
```bash
# ❌ 旧：curl RSS（格式不统一）
# ✅ 新：opencli，结构化YAML
opencli 36kr news
```

## 注意

- 需cookie的源（知乎/小红书）待配置Chrome Bridge后启用
- 输出YAML格式，可用 `| head -30` 限行
- 超时（15s+）时fallback到旧curl方案
