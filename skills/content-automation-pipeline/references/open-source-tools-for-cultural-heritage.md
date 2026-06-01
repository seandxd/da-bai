# 文化遗产/AI文创相关开源工具评估

> 2026-05-06 首次探索。用于快速评估开源工具能否融入白泽造物的内容创作/数字人/研学/漫剧四大业务方向。
> 探索方法：GitHub API 搜索 → 代码结构分析 → 安装依赖评估 → 实际运行测试

## 评估框架

| 维度 | 权重 | 说明 |
|------|:----:|------|
| 对口白泽业务 | ★★★★★ | 内容创作/数字人/漫剧/研学/文旅IP |
| 环境可运行 | ★★★★★ | 容器内无GPU/无显示/无Docker-in-Docker/网络慢 |
| 依赖复杂度 | ★★★☆☆ | Python < Node < Docker < C/C++ < GPU |
| 知识可复用 | ★★★☆☆ | 架构/思路可借鉴即使跑不了 |

## 项目的业务对口度排序

### S级（直接对口）

| 项目 | ⭐ | 语言 | 对口 | 运行结论 |
|------|:---:|:----:|:----:|:--------:|
| **openOii** | 291 | Python+React | 漫剧生成平台 | ❌ 需Docker(PostgreSQL+Redis) |
| **Toonflow-app** | 7636 | Vue3+TS | AI短剧创作 | ❌ Electron桌面应用，无显示环境 |

### A级（部分对口）

| 项目 | ⭐ | 语言 | 对口 | 运行结论 |
|------|:---:|:----:|:----:|:--------:|
| **ai-knowledge-graph** | 2257 | Python | 文化IP知识图谱 | 🔶 纯Python轻量，pip安装网络慢未成 |
| **Duix-Avatar** | 12905 | C | 数字人 | ❌ 需GPU+编译环境，太重 |

### B级（思路可借鉴）

| 项目 | ⭐ | 语言 | 思路价值 | 运行结论 |
|------|:---:|:----:|:--------:|:--------:|
| **openOii的8 Agent协作** | — | FastAPI | Agent分工模式可直接复用到Hermes多Profile | ✅ 可借鉴 |
| **Toonflow的故事→动画管道** | — | Electron | 理解将文本转视觉媒体的工程链路 | ✅ 可借鉴概念 |

## 各项目详细评估

### openOii (Xeron2000/openOii)

**⭐291 | Python+FastAPI+React | 8-Agent漫剧生成**

架构：8个Agent协作（Onboarding→Director→Scriptwriter→CharacterArtist→StoryboardArtist→VideoGenerator→VideoMerger→Review）

**运行需求**：
- Python 3.10+ ✅ 已有
- Node.js 18+ ✅ 已有
- PostgreSQL 14+ ❌ 未安装
- Redis 6+ ❌ 未安装
- FFmpeg 4.0+ ❌ 未安装
- 容器内无Docker，无法用docker-compose

**建议**：Agent协作架构值得复用到Hermes的多Profile流程中。openOii的8个Agent各自专注于单一任务（剧本/角色/分镜/视频），跟白泽的内容工兵/侦察兵/商务助理分工逻辑一致。

### Toonflow (HBAI-Ltd/Toonflow-app)

**⭐7636 | Vue3+TypeScript+Electron | AI短剧创作**

功能：将小说/剧本转化为动画短剧，集成AI编剧、智能分镜、角色与视频生成。

**运行需求**：
- Electron桌面应用，需要X11/显示环境 ❌ 容器无此条件
- GitHub克隆超时（4分钟+未完成，exit code 128）

**建议**：不能运行但概念对口。如果白泽走"AI漫剧"路线，Toonflow的故事→分镜→视频管道是值得研究的参考架构。

### ai-knowledge-graph (robert-mcdermott/ai-knowledge-graph)

**⭐2257 | Python+NetworkX+PyVis | AI知识图谱生成器**

功能：从非结构化文本自动生成交互式知识图谱（HTML可视化）。

**运行需求**：
- Python 3.10+ ✅
- networkx+pyvis+requests+pandas → 标准轻量包，阿里云镜像可装

**克隆结果**：✅ 成功克隆（99秒完成，207KB）
**安装结果**：❌ pip install 超时（网络慢）

**建议**：这是最值得在环境改善后安装体验的项目。networkx+pyvis生成的HTML可交互知识图谱，正好用于将碎片化的文化故事/非遗资料组织成可视化的知识网络。可用于：
- 触身历史活动的成果展示（访客看到的不是零散故事卡，而是一张"文化知识地图"）
- 文旅客户提案（用图谱展示文化IP的多维关联，比PPT更好说服）

### Duix-Avatar (duixcom/Duix-Avatar)

**⭐12905 | C语言 | 开源数字人**

功能：AI数字人/虚拟人，支持离线视频生成和数字人交互。

**运行需求**：
- C语言编译环境（CMake等）
- GPU（NVIDIA CUDA）
- 模型文件下载
- 重量级部署

**建议**：不实用。等有实际数字人客户需求再回头看。当前白泽的数字人能力用Meoo/豆包即足。

## 下次再试的队列

当网络环境改善后，优先安装体验的顺序：

1. **ai-knowledge-graph** —— pip install networkx pyvis, 跑 `python3 generate-graph.py --input 故事卡文本.md --output 图谱.html`
2. **openOii** —— 如果容器能跑Docker，用docker-compose up -d体验完整8-Agent漫剧创作
3. **Toonflow** —— 需要在有桌面环境的机器上安装体验

## GitHub API搜索技巧

```bash
# 搜索特定领域的高星项目
curl -s "https://api.github.com/search/repositories?q={关键词}&sort=stars&per_page=5"

# 获取单个项目详情
curl -s "https://api.github.com/repos/{owner}/{repo}"

# 注意：匿名API有60次/小时限制，用token可提升到5000次/小时
```
