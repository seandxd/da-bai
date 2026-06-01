# Local Deep Research 架构分析 —— 借鉴点

> 2026-05-08 分析。项目：LearningCircuit/local-deep-research（⭐6613）
> 定位：通用AI深度研究助手，学术/技术文档场景，~95% SimpleQA精度
> 分析目标：提取可直接融入白泽内容创作流水线的设计模式

## 项目速览

| 项目 | 数据 |
|------|------|
| 仓库 | github.com/LearningCircuit/local-deep-research |
| 授权 | MIT |
| 安装 | `pip install local-deep-research` / Docker |
| Python | 3.12+, LangChain ~1.2, Flask, SQLCipher |
| 硬件 | 推荐3090(24G)跑本地模型；也支持云端API |

## 核心架构

```
用户提问
  ↓
AdvancedSearchSystem（调度器）
  ├── 20+ 搜索策略（标准/并行/深度/自适应/langgraph-agent等）
  ├── 10+ 搜索引擎（DDG/arXiv/PubMed/Wikipedia/Google PSE等）
  ├── 去重、限速、引文追踪
  ↓
IntegratedReportGenerator（报告生成器）
  ├── Phase 1: 初始研究 → 生成目录结构（LLM判断内容类型+最佳结构）
  ├── Phase 2: 逐节研究+撰写（每节只搜1轮，带"已写过"上下文）
  └── Phase 3: 格式整理 → 带引用的Markdown报告
```

## 五个可借鉴的设计模式

### ① 上下文积累 + 防重复（直接可用）

**LDR的做法**：
- 写每个章节前，把前面已写的内容打包成 context block
- block 开头写 `=== CONTENT ALREADY WRITTEN (DO NOT REPEAT) ===`
- 限制最多3个section、4000字符（防止小模型溢出）
- 按句子边界截断，不是硬切

**在我们的流水线里怎么用**：
- 选题策划Agent出大纲后→素材研究Agent写每个模块时带上前几块的输出
- 写作Agent写多段内容时，每段带上前两段的"已写内容摘要"
- 示例 prompt 模板：
```
=== 前面已写的内容（请勿重复）===
{context}
=== 结束 ===
重点：以上内容已经写过了。请写新信息，不要重复这些观点、案例或数据。
```

### ② 搜索引擎降级（直接可用）

**LDR的做法**：
- 支持10+搜索引擎，按可用性 fallback
- `SearXNG → DuckDuckGo → Google PSE → arXiv → Wikipedia` 逐级尝试
- 每个引擎有独立限速器和超时控制（tenacity+retry）

**在我们的流水线里怎么用**：
这套 fallback 逻辑和我们已经有的数据源优先级完全一致：
```
bb-browser site adapter → 品橙旅游 → 36氪RSS → 头条热榜JSON → 记忆知识
```
每次采集时先查可用性，不可用的自动跳过并标注，不卡住整条流水线。

### ③ 20+ 搜索策略的模式工厂（知识参考）

**LDR的做法**：
```python
# search_system_factory.py — 策略工厂模式
strategy = create_strategy(
    strategy_name="source-based",     # 根据名字创建不同策略
    model=llm,
    search=search_engine,
    settings_snapshot=settings,
)
```
每个策略是独立模块，用户可以在设置里选不同的研究策略。LangGraph Agent 是最新的自主策略——LLM决定搜什么、用哪个引擎、什么时候合成。

**对我们的启发**：
- 当前流水线只有一种模式（三模式但本质相同）。如果以后需要"深度研究模式"（多轮搜索+交叉验证），可以用工厂模式解耦
- 不需要20种，但"快速/标准/深度"三种策略可以做成独立类，便于迭代

### ④ 引文追踪系统（轻度可用）

**LDR的做法**：
```python
self.citation_handler = CitationHandler(model)
self.all_links_of_system = []   # 所有来源URL追踪
```
每次搜到的来源都打标记，最终报告里自动生成引用标注 `[source]`。

**在商业提案里的价值**：
- 提案里的"XX政策支持"如果带上来源链接，可信度翻倍
- 我们的商业决策Agent输出时，如果提到案例/政策/数据，可以标注来源并生成末尾参考资料列表
- 当前是纯黑盒输出（LLM直接写），加引文后客户觉得"这是有根据的"

### ⑤ 进度回调解耦（轻度可用）

**LDR的做法**：
```python
progress_callback(message, percent, metadata)
# → 更新前端UI进度条、显示当前阶段
```
report_generator 和 search_system 都接受回调参数，在长时间运行的研究过程中实时反馈。

**在Gradio应用里的价值**：
- Agent页面如果跑三步链（策略→预算→营销），加进度显示"正在分析市场…（30%）"
- Gradio 的 `gr.Progress()` 组件可以直接接入
- 对客户演示来说，"正在计算…"比"请等待…"感觉专业得多

## 我们不抄的部分

| LDR的功能 | 原因 |
|----------|------|
| SQLCipher加密数据库 | PoC不需要，增加部署复杂度 |
| 30+ LangChain依赖 | 太重了，容器的pip install timeout |
| Docker部署 | 目标在Windows `python main.py` 直接跑 |

## 引用来源

- 源码：github.com/LearningCircuit/local-deep-research（MIT）
- 分析日期：2026-05-08

---

## 附录：GitHub API 源码研究方法论

本分析过程中通用的一套可复用的研究方法：

### 1. 快速探查结构

先通过GitHub Contents API获取仓库根目录列表，了解项目类型和技术栈：

```python
import urllib.request, json
url = "https://api.github.com/repos/{owner}/{repo}/contents/"
req = urllib.request.Request(url, headers={"User-Agent": "Hermes"})
with urllib.request.urlopen(req, timeout=15) as r:
    files = json.loads(r.read())
for f in files:
    print(f["type"], f["name"])
```

关键信号：
- `package.json` / `pyproject.toml` → 依赖和技术栈
- `docker-compose.yml` / `Dockerfile` → 部署方式
- `.env.example` → 配置要求
- `src/` / `lib/` / `app/` → 架构布局
- `.claude/` → Claude/Hermes技能配置
- README.md / LICENSE → 项目定位和授权

### 2. 分层深入下载

**层1 — 项目级文件**：README.md, package.json/pyproject.toml, LICENSE, .env.example
→ 了解项目定位、依赖、技术栈

**层2 — 核心源文件**：main.py, server.js, app/page.tsx 等架构关键文件
→ 了解调用链路和模块设计

**层3 — 实现细节**：各目录下的 __init__.py 或 index.ts 了解子模块职责

下载方法：

| 方法 | 命令 | 适用场景 |
|------|------|---------|
| **GitHub API** | `curl api.github.com/repos/X/Y/contents/path \| python3 -c "base64解码"` | 首选，有速率信息，单文件~2秒 |
| **raw直链** | `curl raw.githubusercontent.com/X/Y/main/path` | 已知路径、大文件、API限流后的回退 |
| **API取目录+B下载** | 先用API获目录列表，再用raw直链逐文件 | 大目录且有多文件需要 |

速率限制：匿名60req/h，带token 5000req/h。大文件（>1MB）优先用raw直链。

### 3. 架构分析框架

下载完成后，按以下维度分析：

| 维度 | 关注点 |
|------|--------|
| **调用链路** | main入口 → 路由/调度 → 核心逻辑 → 输出 |
| **设计模式** | 工厂模式、策略模式、观察者、链式、管线 |
| **依赖分析** | 哪些是生产必需，哪些是可选/可替代 |
| **搜索/降级逻辑** | 搜索有几次fallback？超时处理？重试机制？ |
| **输出格式** | Markdown/JSON/报告结构？有没有引文？ |
| **和我们的对比** | 同样功能我们怎么做的？差距在哪？可以借鉴什么？ |

### 4. 常见pitfalls

| 问题 | 处理方式 |
|------|---------|
| git clone 超时 | 用 API 逐文件下载，不要 clone 整个仓库 |
| API 60次/小时限流 | 优先下载关键文件（README+核心模块），非关键文件用 raw 直链 |
| 大文件（>1MB且不是文本） | 先看是否真的需要，不需要跳过；需要则用 raw 直链并设置长超时 |
| 中文文件名/路径 | API JSON 中的 name/path 字段自动处理了编码，直接用即可 |
| API返回400 | 可能是URL中的中文未编码，用 `urllib.parse.quote()` 编码后再请求 |
| 目录很深 | 先看 `__init__.py` / `index.ts` 了解模块结构，再决定是否需要深入 |

### 5. 产出标准

每次项目分析后，产出一个 Markdown 分析文件，放在技能库的 `references/` 目录下，包含：

1. **项目速览**（star数、授权、语言、快速安装命令）
2. **核心架构**（框图或文字描述）
3. **关键设计模式**（至少列出3个值得借鉴的）
4. **和本地的对比表**（功能/实现方式/优劣势）
5. **具体借鉴建议**（可以直接抄的部分和需要改造的部分）
6. **引用来源**

分析文件命名规范：`references/{project-name}-analysis.md`
