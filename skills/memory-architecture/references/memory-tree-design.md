# 白泽记忆树设计（Memory Tree）

> 参考来源：OpenHuman Memory Tree（Rust实现，13k⭐）  
> 参考日期：2026-05-19  
> 适配：白泽造物内容知识体系

## OpenHuman Memory Tree 核心设计

**数据结构：** 每个数据源的内容切碎 → 压缩≤3K Token的Markdown片段 → 按主题/时间线/关联对象评分和层级摘要 → 折叠成树

**双存储：**
- SQLite数据库（机器读）— 结构化树节点、关联、评分、时间线
- 同步生成.md文件到Obsidian vault（人读）— **双向透明**

**双向透明**：人可以直接在Obsidian中查看/编辑Agent的"记忆"，Agent也读Obsidian里改过的内容。

**灵感来源**：Andrej Karpathy的Obsidian Wiki工作流。

## 白泽适用性分析

### 当前状态 vs 目标

| 维度 | 当前（扁平） | 目标（树形） |
|:----|:-----------|:-----------|
| 结构 | Active Memory 14条 + wiki手工页 | 多级树：根→业务线→项目→节点 |
| 存储 | Hermes memory + 独立wiki | SQLite树 + wiki/Obsidian双向 |
| 关联 | 无（各条目独立） | parent/children/tag自动关联 |
| 构建 | 手动写wiki和memory | 素材入库自动切碎→评分→挂树 |
| 压缩 | 无限制 | 每节点≤3K Token |

### 建议的树结构

```
白泽造物（根）
├── 业务线
│   ├── IP活化
│   ├── AI共创
│   ├── 品牌新生
│   └── 文化营造
├── 方法论
│   ├── 三件套
│   │   ├── 品牌手册
│   │   ├── 公众号标准
│   │   └── 大白准则
│   ├── 烟火派
│   │   ├── 开篇三式
│   │   ├── 中间展开法
│   │   └── 结尾三招
│   └── 白泽系中心词
├── 知识库
│   ├── entities/（实体：项目/工具/人物）
│   ├── concepts/（概念：方法论、框架、模式）
│   └── raw/（原始素材：文章、链接、信号）
├── 运营
│   ├── cron任务
│   ├── 工具链
│   └── 连接配置
└── 产出
    ├── 已发布文章
    ├── 提案/方案
    └── 实验案例
```

### 节点属性设计

```yaml
每个节点包含：
- id: 唯一标识
- parent: 父节点id
- children: [子节点id列表]
- type: 业务线/方法论/概念/素材/产出
- title: 短标题
- summary: ≤3K Token的Markdown摘要
- tags: [标签列表]
- sources: [来源链接/文件路径]
- confidence: high/medium/low（信息可靠度）
- created: 日期
- updated: 日期
- related: [关联节点id列表]（跨分支关系）
```

### 实施建议

**Phase 1 — 手动搭骨架**
在现有wiki目录结构上，给每个实体/概念页加 `parent` 和 `children` 字段，建立树形关联。

**Phase 2 — 半自动化**
写脚本：新素材入库时自动识别主题→匹配已有节点→挂到对应父节点下。

**Phase 3 — 全自动**
模仿OpenHuman：数据源切碎→压缩≤3K→评分→层级摘要→折叠成树。SQLite存储结构，同步生成Obsidian .md。

---

**关联skill：** memory-architecture（双轨制基础）、memory-extractor（自动萃取）
