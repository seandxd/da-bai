# Local Deep Research 架构研究笔记（2026-05-08）

> github.com/LearningCircuit/local-deep-research ⭐6.6K+ — AI-powered deep research assistant

## 架构快照

```
用户提问
  ↓
AdvancedSearchSystem（核心调度器）
  ├── 20+搜索策略（standard/source-based/rapid/parallel/langgraph-agent...）
  ├── 10+搜索引擎（DuckDuckGo/SearXNG/arXiv/PubMed/Wikipedia/Google PSE...）
  ├── 去重/限速/引文追踪
  ↓
IntegratedReportGenerator（报告生成器）
  ├── Phase 1: 初始研究 → 生成目录结构
  ├── Phase 2: 逐节研究+撰写（带上下文积累防重复）
  └── Phase 3: 格式整理
  ↓
输出：带引用的Markdown/PDF报告
```

技术栈：LangChain + Flask + SQLCipher + SearXNG + Ollama

## 可借鉴的设计模式

### 1. 上下文积累 + DO NOT REPEAT（已用到提案引擎）

```python
def _build_previous_context(self, accumulated_findings):
    """构建"已写内容勿重复"上下文块"""
    recent = accumulated_findings[-3:]  # 最近3段
    context = "\n\n---\n\n".join(recent)
    
    if len(context) > 4000:
        context = context[:4000] + "\n[...truncated]"
    
    return (
        f"\n\n=== CONTENT ALREADY WRITTEN (DO NOT REPEAT) ===\n"
        f"{context}\n"
        f"=== END OF PREVIOUS CONTENT ===\n\n"
        f"CRITICAL: The above content has already been written. "
        f"Do NOT repeat these points. Focus on NEW information.\n\n"
    )
```

### 2. 搜索降级策略

不是所有搜索引擎都能用 → 自动降级：
- 主引擎不可用 → 次引擎
- 搜索结果不足 → 提高宽松度
- 所有引擎都挂 → 用LLM自身知识（带声明）

### 3. 引文追踪

所有搜索来源都打下标记并在最终报告里引用。
我们的Agent提案可以借鉴——引用「根据XX案例/XX政策文件」增加可信度。

### 4. 多种搜索策略动态切换

20+策略各有优缺点，用户可以手动选择或让系统自动选。
我们对标不需要这么多，但「标准模式/深度模式/快速模式」的分级思路可以保留。

### 无需复制的

- SQLCipher加密 → PoC不需要
- 30个LangChain包 → 太重
- Docker+3090 → 目标Windows `python main.py`
