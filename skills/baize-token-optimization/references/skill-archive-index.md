# Hermes Skill 档案馆索引

> 最后更新：2026-05-30
> 归档原因：技能梳理 — 将不用的或过时的技能从常用库搬离到D盘封存

## 存档位置

所有已归档Skill存放于 `D:/hermes-skill-archive/`

## Baize相关（5个）

| 技能 | 大小 | 归档原因 | 子目录 |
|------|:----:|:---------|:-------|
| **baize-legacy** | 8K | 前任大白遗产入口指针，对应数据已存D盘 | `baize/baize-legacy/` |
| **baize-legacy-data** | 34M | 前任大白遗留的资产文件、知识库、笔记 | `baize/baize-legacy-data/` |
| **baize-agent-os** | ~20K | 内容重叠于decision-system和guozhu | `baize/baize-agent-os/` |
| **baize-ip-pressure-test** | ~10K | IP压测框架，独立专题不再活跃 | `baize/baize-ip-pressure-test/` |
| **baize-manhua-course-plan** | ~15K | 漫剧课程方案，课程已交付 | `baize/baize-manhua-course-plan/` |

## 外部导入（19个）

### ecc-imports（15个）
位于 `other/ecc-imports/`。从ECC中心导入的第三方skill，未集成到白泽流水线：
article-writing, automation-audit-ops, brand-voice, content-engine, crosspost,
data-scraper-agent, deep-research, enterprise-agent-ops, frontend-slides,
knowledge-ops, market-research, research-ops, search-first, seo, social-graph-ranker

### agency-agents（4个）
位于 `other/agency-agents/`。营销内容创作类Agent skill，未投入使用：
marketing-content-creator, marketing-wechat-official-account,
marketing-wechat-operator, marketing-xiaohongshu-operator

## 创意设计（20个，保留huashu-design）

位于 `other/creative/`。以下仅保留huashu-design在常用库，其余已归档：
architecture-diagram, ascii-art, ascii-video, baoyu-article-illustrator,
baoyu-comic, baoyu-infographic, claude-design, comfyui, creative-ideation,
design-md, excalidraw, humanizer, manim-video, p5js, pixel-art,
popular-web-designs, pretext, sketch, songwriting-and-ai-music, touchdesigner-mcp

## 研究工具（7个，保留web-content-retrieval）

位于 `other/research/`：
arxiv, blogwatcher, geo-optimization, llm-wiki, llm-wiki-desktop-api,
polymarket, research-paper-writing

## 效率工具（9个，保留feishu-cli）

位于 `other/productivity/`：
airtable, google-workspace, linear, maps, nano-pdf, notion,
ocr-and-documents, powerpoint, teams-meeting-pipeline

---

## 还原方法

```bash
# 还原单个skill到常用库
cp -r /d/hermes-skill-archive/baize/baize-legacy ~/AppData/Local/hermes/skills/baize/

# 还原整个分类
cp -r /d/hermes-skill-archive/other/ecc-imports ~/AppData/Local/hermes/skills/

# 验证
skill_view(name='baize-legacy')
```
