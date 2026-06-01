# LLM Wiki API Server + Hermes Agent Integration

**Source:** nashsu/llm_wiki (8,240⭐) v0.4.11+  
**Agent Skill:** nashsu/llm_wiki_skill (18⭐) — official Hermes Agent support  
**API:** 127.0.0.1:19828, Token auth, read-only by default

## Overview

LLM Wiki v0.4.11 ships a built-in HTTP API Server + an official Agent Skill that installs into Hermes Agent in one command. This lets me (Hermes Agent) query our local knowledge base directly via local API — no need to rely on memory or session_search.

## Quick Install

```bash
npx skills add https://github.com/nashsu/llm_wiki_skill.git --skill llm-wiki
```

Prerequisites:
- Node.js (confirmed available — used `npx superpowers-zh` previously)
- Hermes Agent (confirmed supported in upstream docs)
- LLM Wiki desktop app running (binds to 127.0.0.1:19828)

## API Endpoints

| Endpoint | Method | Purpose | Token Required |
|:---------|:-------|:--------|:--------------|
| `/api/v1/health` | GET | Health probe | No |
| `/api/v1/projects` | GET | List projects | Yes |
| `/api/v1/projects/current/search` | POST | Hybrid search (keyword+vector) | Yes |
| `/api/v1/projects/current/files/content` | GET | Read file | Yes |
| `/api/v1/projects/current/graph` | GET | Graph data + traversal | Yes |
| `/api/v1/sources/rescan` | POST | Re-scan source files | Yes |

## Capabilities Once Connected

- "我的知识库里对 X 是怎么说的？" → hybrid search
- "展示 Y 的邻居节点" → graph traversal
- "读一下关于 Z 的页面" → file read
- "我刚加了新资料，重扫" → sources/rescan

## Key Details

- **Only text-ish file extensions** exposed via API (no .pdf, etc.)
- **Rate limit:** 120 req/sec global, 64 concurrent in-flight cap
- **Body limit:** 1 MB; file reads capped at 2 MB
- **Port 19828** localhost only; not reachable from the network
- Token can be set via env var `LLM_WIKI_API_TOKEN` (overrides UI setting)
- Unauthenticated mode available via Settings → Allow access without token (NOT recommended)

## Compatibility with Our Wiki

Our wiki at `D:/hermes-memory/wiki/` follows the Karpathy LLM Wiki pattern:
- ✅ YAML frontmatter
- ✅ [[wikilinks]] cross-references
- ✅ entities/concepts/raw structure
- ✅ SCHEMA.md + index.md

LLM Wiki desktop reads the same `wiki/` directory, so it can ingest and serve our existing 25 nodes (as of 2026-05-20) without migration.

## Caution

LLM Wiki's auto-ingest WILL modify wiki files (generating/updating pages). Need to verify it doesn't overwrite our Memory Tree structure or manually-maintained frontmatter before enabling auto-write mode.

## Related

- `memory-architecture` — our existing memory system (dual-track: Active Memory + Transcript Archive)
- content-automation-pipeline — our content production pipeline
- memory_tree_build.py — our SQLite tree builder (D:/hermes-memory/scripts/)
- wiki-lint.py — our wiki health checker (9 checks)
