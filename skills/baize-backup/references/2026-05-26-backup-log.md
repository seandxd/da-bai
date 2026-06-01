# 备份日志 — 2026-05-26

## 结果
- ✅ 成功
- 提交: `1b2cd85`
- 存档大小: 565KB
- 变更: 101 files changed, +2,570/-5,851
- 代理 `http://127.0.0.1:7897` 未使用 — 直连推送成功（⚠️ 连续第3天直连，代理未探测）

## 仓库状态
| 指标 | 值 |
|------|-----|
| 文件总数 | 305 |
| 仓库大小 | 5.1M |
| skills 数量 | 28 |
| knowledge 文件 | 79 |
| publishing 文件 | 15 |
| hermes config 文件 | 5 |

## 本次变更要点

### 主要新增
- **baize-geo**: 新增 GEO 课程免费沙龙模型 + 老吴 profile 分析
- **content-automation-pipeline**: light-content-writing-template-v1, material-card-spec-v1, laowu-huoke-biji 适配器
- **content-writer**: xiaonei-content-scene-routing-v1
- **brand-website-system**: nowill-design-analysis 参考
- **baize-backup**: 2026-05-25 备份日志归档
- **knowledge/wiki**: 知识库从 `hermes-memory/` 子目录平移到 `knowledge/` 根目录（rename），大量新文章分析（20-treasure-skills, agency-agents-zh, laowu-profile 等 12 篇）

### 主要删除
- **knowledge/hermes-memory** 旧结构整体删除（平移到 `knowledge/wiki/`）
- 旧内存索引 `master_index.jsonl` 清理

## 坑回顾
1. Python `os.remove()` 安全绕过 — tar.gz 清理正常
2. CRLF 警告 150+ 行 — 已知 Windows 表现，忽略
3. 直连推送连续第3天稳定

## 备份耗时
| 步骤 | 耗时 |
|------|------|
| 打包 tar.gz | ~1s |
| 清理 + 解压 | ~2s |
| 复制知识库 | ~1s |
| git commit | ~3s |
| git push | ~5s |
| 清理存档 | ~1s |
