# GEO 开源生态调研（2026-05-16）

## 核心发现

| 维度 | 判断 |
|:----|:-----|
| 赛道热度 | 极热，最大项目7306⭐，2026年爆发 |
| 中文GEO工具 | 完全空白 ← 白泽蓝海 |
| 文旅GEO | 无专门方案 ← 白泽差异化 |
| 中国AI引擎 | 无工具针对DeepSeek/Kimi做优化 |

## Top 10 开源项目

### 第1梯队: 可直接使用的工具

| 项目 | ⭐ | 许可 | 说明 |
|:----|:-:|:----|:-----|
| **GEO Optimizer Skill** (Auriti-Labs) | 422 | MIT | ✅ 已安装。Python CLI，47项GEO审计，`pip install geo-optimizer-skill` |
| **GEOFlow** (yaojingang) | 1,621 | Apache-2.0 | 完整GEO内容生产系统，PHP+PostgreSQL，Docker部署，含中文后台 |
| **Awesome-GEO** (luka2chat) | 242 | — | GEO资源汇总，竞品分析参考 |

### 第2梯队: Claude Code Skills（技术参考）

| 项目 | ⭐ | 说明 |
|:----|:-:|:-----|
| **GEO-SEO Claude** (zubair-trabzada) | 7,306 | 可引性评分/AI爬虫分析/Schema标记/PDF报告 |
| **Claude SEO** (AgriciDaniel) | 6,616 | 25子技能+18子Agent，覆盖技术SEO/E-E-A-T/Schema/GEO/AEO |
| **SEO/GEO Skills** (aaron-he-zhu) | 1,631 | CORE-EEAT(80项)+CITE(40项)框架，支持35+AI平台 |
| **GTM Engineer Skills** (onvoyage-ai) | 896 | 16项基础检查+6个智能维度，完整工作流 |

### 第3梯队: 研究/知识图谱

| 项目 | ⭐ | 说明 |
|:----|:-:|:-----|
| **AutoGEO** (CMU) | 145 | ICLR 2026论文实现，RL重写内容，可分析中文AI引擎偏好 |
| **Strwythura** (DerwenAI) | 224 | 知识图谱+GraphRAG，适合构建文旅知识体系 |
| **Bright Data GEO AI Agent** | — | CrewAI多Agent协作审计，需付费API |

## 商业竞品
- Geol.ai: 综合GEO平台，50+质量评分因子
- OptimizeGEO: 跨平台可见度评分
- Otterly.AI: AI搜索引擎排名追踪
- Peec AI: AI品牌提及分析
- Surfeo: SMB GEO平台
- Frase: 代理型SEO/GEO平台

## 白泽差异化方向
1. 中文GEO工具：完全空白
2. 文旅行业GEO：无专门方案
3. 中国AI引擎优化（DeepSeek/Kimi）：无工具
4. 在地文化知识管理：无结构化工具

## 审计实测（品橙旅游，2026-05-16）

`geo audit --url https://www.pinchain.com --format text`
耗时43秒，全47项通过。

**关键发现**：
- ✅ robots.txt配得好 — 24种AI爬虫全开放
- ❌ 无llms.txt — AI导航文件缺失
- ❌ 无JSON-LD Schema — AI看不懂网站定位
- ❌ 品牌信号0/10 — 全网无知识图谱引用
- ❌ 无RSS feed、无AI发现端点

**典型修复清单**（白泽可售服务）：
1. 生成llms.txt（5分钟）
2. 注入Organization + Article Schema（10分钟）
3. 加品牌知识图谱链接（15分钟）
4. 开AI发现端点（5分钟）
