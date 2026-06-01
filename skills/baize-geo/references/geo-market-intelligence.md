# GEO Market Intelligence for Baize Works

_Compiled 2026-05-16 from GitHub research and geo-optimizer-skill installation._

## 1. What is GEO

GEO (Generative Engine Optimization) = making your content visible and citable in AI search engines (ChatGPT, Perplexity, Claude, Gemini, DeepSeek, Kimi). The "SEO for the AI era."

Unlike SEO (keyword/crawl/rank), GEO focuses on:
- **llms.txt** — AI crawler guide file (standard by Google/OpenAI)
- **Schema.org JSON-LD** — structured data for AI to extract facts
- **Knowledge Graph** — entity relationships AI can traverse
- **E-E-A-T signals** — expertise/authoritativeness/trustworthiness
- **AI crawlability** — robots.txt that allows GPTBot/CCBot/ClaudeBot

## 2. Key Open Source Projects

| Project | Stars | Type | Baize Fit |
|---------|-------|------|-----------|
| GEO-SEO Claude (zubair-trabzada) | 7,306 | Claude Code Skill | Methodology reference |
| Claude SEO (AgriciDaniel) | 6,616 | Agent Skill | 25 sub-skills, 18 sub-agents |
| GEOFlow (yaojingang) | 1,621 | CMS | PHP+PostgreSQL, Chinese UI |
| SEO/GEO Skills (aaron-he-zhu) | 1,631 | Agent framework | 80 CORE-EEAT + 40 CITE checks |
| GEO Optimizer (Auriti-Labs) | 422 | Python CLI | ✅ Installed locally |
| Awesome-GEO (luka2chat) | 242 | Resource list | Competitor reference |
| Strwythura (DerwenAI) | 224 | Knowledge Graph | Cultural/文旅 knowledge base |
| AutoGEO (CMU) | 145 | Academic (ICLR 2026) | RL-based content rewrite |

## 3. Commercial Competitors

| Tool | Focus | Weakness vs Baize |
|------|-------|-------------------|
| Geol.ai | 50+ quality factors | English-only, SaaS pricing |
| OptimizeGEO | Cross-platform visibility | No Chinese AI engine support |
| Otterly.AI | AI SERP rank tracking | $49+/mo, no 文旅 specialization |
| Peec AI | Brand mention analysis | No content generation |
| Surfeo | SMB platform | US/Europe focused |

## 4. Baize Differentiation

**Chinese GEO** — complete whitespace. No tool optimizes for DeepSeek/Kimi/Baidu AI search.
**Cultural 文旅 GEO** — no specialized solution. General GEO tools don't understand Chinese cultural IP/KPI.
**Local offline + online** — Baize understands both the physical space (老街/社区) and its digital representation.

## 5. Baize GEO Product Tiers

```
Layer 1: Audit (one-off)           ¥599-1,999
Layer 2: Optimization (monthly)    ¥3,999-9,999
Layer 3: Monitoring (annual)       ¥29,999-99,999
```

## 6. Installed Tool

- `geo-optimizer-skill` v4.10.4 (MIT, offline, no API key)
- 9 of 10 commands working (audit blocked by missing VC++ Redistributable — needs admin install)
- Path: `C:\Users\seanjob\AppData\Local\Programs\Python\Python311\Scripts\geo.exe`
- Python package: `geo_optimizer` (import path)
