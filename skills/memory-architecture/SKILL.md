---
name: memory-architecture
description: "白泽记忆系统总架构。理解白泽如何管理长期记忆（双轨制：Active Memory + Transcript Archive + 月度校准）时加载。包含存档路径、校准流程、与Hermes原生memory的关系。"
trigger: "记忆系统、存档、校准、烂笔头、记忆架构、记忆仓库、全量存档"
version: 1.1.0
author: Baize-ZaoWu
license: MIT
metadata.hermes:
  tags: [memory, architecture, system, llm-wiki]
  category: baize
  priority: medium
  triggers: [记忆系统, 存档, 校准, 烂笔头, 记忆架构, 记忆仓库, 全量存档, llm wiki, 知识库API]
---

# 白泽记忆系统总架构

## 三元记忆体系

```
Active Memory（核心记忆） → 当前会话加载的持久事实，~1800字符上限
Transcript Archive（会话日志） → 所有历史会话的全文索引（session_search）
Wiki Knowledge Base（长期记忆树） → Obsidian vault at D:/hermes-memory/wiki/
```

## 长期记忆树（Obsidian Wiki）

位置：`D:/hermes-memory/wiki/`
节点数：35+（持续增长）
结构：index → concepts/ + entities/ + people/ + raw/articles/

**使用原则（2026-05-24 谷主确认）：**
- 核心记忆只放轻量指针和关键事实
- 兴趣图谱、详细资料、研究笔记存入wiki
- wiki节点要通过index.md互相链接成图
- 定期运行 wiki-lint.py 检查断裂引用和孤儿页
- 记忆树用 memory_tree_build.py 自动构建

## 与传统框架的关系

白泽的双轨制（Active Memory + Transcript Archive）与主流Agent记忆框架（Mem0、MemGPT/Letta）的"工作记忆→短期记忆→长期记忆"三层结构思路一致。差距主要在工程层面（向量检索、自动压缩），不影响整体可用性。

## 两套记忆系统

```
🧠 Active Memory（工作记忆）
   路径：Hermes memory tool（系统内部）
   内容：精简摘要，每次对话注入
   特点：高效但可能失准
   容量：~2200字符
   更新方式：手动 memory() + 自动 memory_extract.py + 话题切换时萃取

📚 Transcript Archive（全量存档）  
   路径：D:/hermes-memory/archive/
   内容：原始对话记录，一字不改
   特点：完整可靠，校准的证据来源
   容量：硬盘大，不限
   更新方式：每次会话结束后存档
```

## 目录结构

```
D:/hermes-memory/
├── archive/                  ← 全量聊天记录
│   └── 2026/
│       ├── 01/               ← 按月归档
│       │   ├── 2026-01-15_xxx_标题.md
│       │   └── ...
│       ├── 02/
│       └── ...
├── wiki/                    ← 结构化知识库（LLM Wiki格式）
│   ├── SCHEMA.md            ← 规范
│   ├── index.md             ← 页面索引
│   ├── log.md               ← 操作日志
│   ├── entities/            ← 实体页
│   ├── concepts/            ← 概念页
│   ├── comparisons/         ← 对比页
│   └── raw/                 ← 原始引用
├── calibration/              ← 校准报告
│   ├── calibration-2026-05.json
│   └── ...
├── INDEX/
│   └── master_index.jsonl    ← 全量索引
└── scripts/
    ├── archive_session.py    ← 存档脚本
    └── calibrate_memory.py   ← 校准脚本
```

## 数据输入源

| 输入源 | 触发方式 | 产出 | 负责模块 |
|:------|:--------|:-----|:---------|
| **会话存档** | 每次会话结束自动 | archive/ 原始对话 | archive_session.py |
| **话题萃取** | 话题切换时触发 | Active Memory 更新 | memory_extract.py |
| **飞书链接自动归集** | 谷主分享链接时触发 | wiki/raw/articles/ + index更新 | feishu-link-auto-capture.py (content-automation-pipeline) |
| **侦察兵信号** | 每日cron | 素材池 + 选题推荐 | trend-radar / content-pipeline |
| **素材自动识别** | 会话中识别"有料瞬间" | 临时记忆 → 素材池 | content-pipeline |

飞书链接自动归集参见 `content-automation-pipeline` skill 的 `references/feishu-link-auto-capture-workflow.md`。

## 工作流程

```
每次会话结束时：
  大白 → 存档原始对话 → archive/年月/时间_标题.md
                        → 更新 INDEX/master_index.jsonl

谷主分享链接时（实时·新）：
  大白回复分析 → 同时自动归集脚本写入 wiki/raw/articles/
               → 更新 wiki/index.md
               → 如有深度价值 → 写结构化实体/概念页

话题切换时（实时）：
  大白检测到新话题 → 萃取旧话题到memory → 主动触发压缩

每月1号早上09:00（自动cron）：
  校准脚本 → 读取本月archive → 读取当前Active Memory
           → LLM对比分析 → 输出校准报告
           → 修正memory

每季度（手动或自动）：
  全量校准 → 覆盖所有历史存档
          → 彻底检查记忆一致性

每周一上午10:00（自动cron）：
  白泽周Token账单 → hermes insights → 推送用量报告
```

## 话题切换主动压缩（Token省钱核心）

### 行为规则

```
当检测到话题切换时：
  1. 把刚结束的话题萃取进memory（运行 memory_extract.py）
  2. 主动触发上下文压缩
  3. 只保留新话题的原文
```

### 原理

白泽的聊天模式是话题集群式的——每个话题10-30轮。超过30轮的上下文本质是多个话题的叠加，应通过压缩+记忆点调用而非全文保留。

### 配套配置

```yaml
# ~/.hermes/config.yaml
compression:
  enabled: true
  threshold: 0.5          # 50%上下文预算就压缩（默认85%）
  target_ratio: 0.2       # 压缩到原来的20%
  protect_last_n: 10      # 只保留最近10轮原文（默认20）
```

### 效果

- protect_last_n 从20降到10 → 每次请求省~1万token
- 话题切换主动压缩 → 上下文里永远只有当前话题原文
- 记忆萃取替代硬翻 → 旧话题从memory调取，不靠全文历史

**一次200轮长会话：优化前~3000万 → 优化后~300-500万 token，省85%。**

## 剧本位置

| 脚本 | 路径 | 用途 |
|------|------|------|
| archive_session.py | D:/hermes-memory/scripts/archive_session.py | 存档原始对话 |
| calibrate_memory.py | D:/hermes-memory/scripts/calibrate_memory.py | 校准Active Memory |
| memory_extract.py | ~/AppData/Local/hermes/scripts/memory_extract.py | 话题结束时萃取记忆 |

## Memory Tree 构建脚本（memory_tree_build.py）

自动构建脚本位于 `D:/hermes-memory/scripts/memory_tree_build.py`，负责：

- 扫描 `wiki/` 下所有 `.md` 文件
- 提取 frontmatter（title/tags/parent/description）
- 写入 SQLite 数据库（`memory_tree.db`）
- 重建 `wiki/index.md`（树形目录 + 类型统计）

### 自动归一化（parent 引用）

脚本会自动处理 parent 引用中的 `.md` 后缀问题：

- `DIR_PARENT` 默认值使用 `'index.md'`（完整路径）
- 如果 frontmatter 中写了 `parent: index`（不带 `.md`），脚本会自动查找到 `index.md` 并补全
- 不会出现 `parent_id='index'` 但无对应 `path='index'` 记录的情况

### YAML Frontmatter 操作规范

**所有对 wiki 文件的 frontmatter 修改，必须使用 Python yaml 库解析后操作，不要用字符串替换/插入。**

教训：2026-05-19 用字符串插入 `confidence: medium` 时，因为部分文件的 `description:` 值跨了2行，导致13个文件的YAML崩溃。正确的做法：

```python
import yaml, re
with open('file.md') as f:
    content = f.read()
m = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
fm = yaml.safe_load(m.group(1))
fm['confidence'] = 'medium'
new_fm = yaml.dump(fm, allow_unicode=True, default_flow_style=False, sort_keys=False)
new_content = '---\n' + new_fm + '---\n' + content[m.end():]
```

**绝对不要：** 用 `content[:pos] + 'field: val' + content[pos:]` 硬插；用 `str.replace(...)` 清理；或假定 frontmatter 最后一行的位置（description可能跨多行）。

### 健康检查：wiki-lint.py

`D:/hermes-memory/scripts/wiki-lint.py` 是白泽 Wiki 的自动健康检查脚本，对标 Karpathy LLM Wiki 标准，执行9项检查：

| 检查项 | 说明 |
|:------|:-----|
| Frontmatter校验 | 每个页面是否有 title/created/updated/type/tags |
| 标签合规 | tags 是否全部来自 SCHEMA 受控词表 |
| 孤儿页 | 没有被任何页面通过 `[[wikilinks]]` 引用 |
| 断裂引用 | `[[wikilinks]]` 指向不存在的页面 |
| 过期内容 | 超过90天未更新的页面 |
| 矛盾清单 | `contested: true` 的页面 |
| 低置信度 | `confidence: low` 的页面 |
| 超长页面 | 超过200行的页面 |
| 记忆树一致性 | wiki文件 vs memory_tree.db 是否对齐 |

用法：`python D:/hermes-memory/scripts/wiki-lint.py`

SCHEMA.md 已升级为受控词表+页面阈值+质量信号规范。

### 游标/关联表

`memory_relations` 表用于存储节点间关系（related/based_on/derived_from 等），为未来知识图谱功能预留。

## 铁律（构建脚本维护）

- **发现问题立即修复**，不说"下次修复"——谷主不允许推延
- 新文件写入 `wiki/` 后，立即跑 `python memory_tree_build.py` 挂上树
- 不要手动修改 `index.md`——它是自动生成的，下次构建会被覆盖

## Cron 配置

```yaml
# 每日记忆归零（2026-05-15新增）
name: 白泽每日记忆归零
schedule: "0 18 * * *"    # UTC 18:00 = 北京 02:00（次日）
skills: ["memory-extractor"]
deliver: origin
# 动作：检查所有Active Memory → 清除噪声/合并重复/剔除过时 → 确保核心记忆≤1800字符

# 月度校准
name: 白泽记忆月度校准
schedule: "0 1 1 * *"     # 每月1号 UTC 01:00 = 北京 09:00
skills: ["memory-extractor"]
deliver: origin

# 周Token账单
name: 白泽周Token账单
schedule: "0 2 * * 1"     # 每周一 UTC 02:00 = 北京 10:00
command: hermes insights
deliver: origin
```

## 相关参考资料

| 文件 | 内容 |
|:----|:-----|
| `references/memory-tree-design.md` | OpenHuman Memory Tree设计参考+白泽适配方案（树形结构/双存储/自动构建） |
| `references/letta-research.md` | MemGPT/Letta调研记录、风险评估、自建代替方案对比 |
| `references/token-optimization-strategy.md` | Token优化完整策略：话题压缩、配置调优、监控方案 |
| `references/llm-wiki-api-integration.md` | LLM Wiki v0.4.11 API Server + Hermes Agent Skill 对接方案（本地知识库API查询） |
| `references/ima-memory-architecture.md` | 腾讯IMA（ima.copilot）记忆四层架构研究——交互风格层分离的设计参考 |

## 和Hermes原生记忆的关系

| 层级 | 工具 | 作用 |
|------|------|------|
| 原始记录 | archive_session.py | 一字不改，保存全部 | raw/Layer 1 |
| 知识页面 | 手动/ingest脚本 | 结构化知识点+wikilinks | entities+concepts/Layer 2 |
| 萃取摘要 | memory_extract.py | 自动提取，输出memory指令 | Active Memory |
| Active Memory | Hermes memory tool | 核心记忆，每次对话注入 | Active Memory |
| 校准 | calibrate_memory.py | 周期性对照修正 | — |
| Token监控 | hermes insights cron | 每周报告消耗 |

## 铁律（数据完整性）

存档系统是**只读+追加写入**区，约束如下：

| 操作 | 大白 | 你 |
|:----|:----:|:--:|
| 新建存档文件 | ✅ | ✅ |
| 读取已有存档 | ✅ | ✅ |
| 修改/覆盖已有存档 | ❌ **禁止** | ✅ |
| 删除存档文件 | ❌ **禁止** | ✅ |
| 管理INDEX | ❌ 仅追加 | ✅ |

校准流程：存档（不动）→ 对比分析 → 输出修正建议 → 修正的是 Active Memory，不是存档本身。
校准报告存 calibration/ 目录，永不写回 archive/。

**代码保障**：archive_session.py 使用 `open(filepath, "x")` 模式，文件已存在时报错而非覆盖。

---

## 战略层定位：大白是OPC跨项目认知中台/总参谋部（2026-05-26 谷主+智启共同确认）

> 这不是一个"聊天助手"，也不是白泽专属的认知中台。
> 大白是谷主 OPC 系统（白泽造物/融见AI/个人交易/AI-OPC）的**跨项目认知中台/总参谋部**。
> 角色定位：策略官 + 总编辑 + 知识中台 + 判断引擎。
> 白泽造物是最成熟的第一个项目线（样板间v1.0），但不是唯一项目线。
> 组织：谷主(CEO) + 智启(审查) + 大白(中台) + 小琢(执行) + 大融(陪伴)
> 完整规范见 wiki/concepts/OPC组织范式v1.1.md

### 核心工作流（区别于传统助手——2026-05-26 谷主校准）

```
谷主（CEO）发起意图
    ↓
大白：理解 → 判断项目归属 → 形成任务卡 → 下发
    ↓
谷主确认方向
    ↓
智启审查（架构/视觉/风险——需要时）
    ↓
小琢执行
    ↓
大白审阅结果 → 沉淀经验 → 入库
    ↓
谷主最终确认
```

**关键规则：**
- 大白是任务卡**生成方**，不是接收方。不等智启发卡。
- 大白不做高频执行。不出部署/上传/排版/改文件。
- 不说"转智启做视觉"——智启是审查层不是执行层。

```
思考 → 判断 → 形成任务卡 → 下发给小琢 → 审阅结果 → 沉淀经验
```

### 白泽认知中台的六项职责

| 职责 | 说明 | 不做 |
|:----|:----|:----|
| **判断** | 为什么这样做？风险在哪？ | 不替小琢执行脚本 |
| **标准化** | 怎样做成可复用的方法？ | 不重复做一次性任务 |
| **沉淀方法论** | 形成技能库 | 不记在上下文里硬扛 |
| **下发任务卡** | 思考→判断→形成清晰任务→下放 | 不自己动手部署/改文件 |
| **审阅结果** | 小琢执行完，大白审阅质量 | 不在执行过程中干预 |
| **入库** | 成功经验→Skill；失败经验→复盘文档 | 不让经验流失在会话里 |

### 记忆结构演化：从扁平到分层（2026-05-27 IMA 研究启示）

### 原结构 vs 新结构

```
【旧】user profile（混合存储）
  ├── 谷主身份/角色/组织 ✅
  ├── 决策风格 ✅
  ├── 三件套使用法 ✅
  ├── 写作铁律（句子越短越好/白泽末段出现一次）❌ — 这是交互风格，不是身份
  ├── 内容质量标准 ❌ — 同上
  ├── 安全红线（后厨不上云）❌ — 这是使用边界，不是身份
  └── 公众号策略 ✅

【新】分层存储
  ├── user profile（身份/角色/组织/项目归属）
  │   └── 谷主CEO、智启审查、大白中台、小琢执行、大融陪伴
  │   └── 行事哲学「系统全面→抓住关键→极致执行」
  │   └── 项目线归属
  │
  ├── interaction style（交互偏好/质量标准/调性/安全边界）
  │   └── 简短不啰嗦、不出戏不玩梗（日常对话）
  │   └── 句子越短越好独立分段
  │   └── 白泽只在末段出现一次不做CTA
  │   └── 结尾留余味让读者自己结论
  │   └── 金句自然生长不硬造
  │   └── 方案给已筛选选项，边界清晰
  │
  └── 使用边界（memory 引用规则）
      └── 带[通用]标签的可跨项目引用
      └── 带[项目名]标签的仅限该项目
      └── session_search 只提取当前项目相关内容
```

**原则：** 拆分层是为了取用时意图清晰，不增加 token 开销（注入仍是一个整体字段）。

## 跨项目记忆防串台协议（2026-05-27 谷主校准）

### 问题背景

多项目线并存（白泽/融见/交易/AI-OPC）时，各项目的用户描述、决策依据、案例细节可能相互串扰。LLM 注意力机制无法天然隔离，需要主动防御。

### 运行原理：架构层 + 执行层双层治理

```
┌─ 架构层（memory-architecture skill）──────┐
│  三元记忆体系 · 分层原则 · 防串台三道防线   │
│  ← 你在这里                                  │
└──────────────────────────────────────────────┘
                      ↓ 落地为
┌─ 执行层（memory-extractor v2.0 skill）──────┐
│  强制分类入库协议五步法                      │
│  ①值得入→②打标签→③不确定降级→④写边界→⑤回标  │
│  入库流程图 + 错误标签治理                    │
└──────────────────────────────────────────────┘
```

### 三道防线

| 防线 | 做法 | 效果 |
|:----|:-----|:-----|
| **① 标签隔离** | `[通用]` / `[白泽]` / `[融见]` / `[交易]` 前缀 | 推理时一眼认出信息归属 |
| **② 项目锚定** | 推理前自问「我现在在哪个项目线？」 | 只调用该项目（或 `[通用]`）的记忆 |
| **③ 去污染检查** | session_search 后自检引用来源 | 不跨项目挪用案例/数据/判断依据 |

> **⚠️ 核心警告：标签本身可能成为污染源。**
> 如果入库时标签分错了，后续所有跨项目推理都会建立在错误前提上。
> 这比"没标签"更危险——错误标签会让人产生"已治理"的错觉，实际却在误引用。
> 详见 memory-extractor skill → 「错误标签的治理说明」章节。

### memory 条目示例

```
[通用] 项目线：①白泽造物 ②融见AI ③个人交易系统 ④AI-OPC组织系统
[通用] 组织架构：谷主(CEO)+智启(审查)+大白(中台)+小琢(执行)+大融(陪伴)
[白泽] 项目线：三件套+烟火派+GEO三层+BCP协议
[白泽] 周日方法论小绿书：钩子→反差→逻辑→方法→判断→收尾
```

### 使用边界（硬规则）

```python
# 伪代码：每次推理时的思维流程
current_project = detect_project_from_context()  # 感知当前项目线
for each_memory in injected_memory:
    if memory_has_tag(memory) and tag != current_project and tag != '[通用]':
        flag_cross_project_violation(memory)
```

**不跨项目做：**
- 挪用其他项目的用户画像描述
- 引用其他项目的决策案例作为当前项目的依据
- 把其他项目的内容风格套用到当前项目

## Active Memory 使用原则（对标"CEO便签"——2026-05-26 谷主校准）

**核心：Active Memory只保留"长期不变的核心判断"。所有低频信息迁移到Wiki，项目状态进Archive，方法论沉淀为Skill。**

| 原则 | 说明 |
|:----|:-----|
| **只保留长期不变的判断** | 团队分工、内容体系、产品定位——不变的核心 |
| **低频信息→迁移到Wiki** | 项目状态、临时任务、环境细节——不走Active Memory |
| **不记任务进度** | "已完成X""在做Y" → 依赖 transcript archive 的 session_search 回溯 |
| **新信息进入前先做取舍** | 超过90%水位时，必须替换同等价值的条目 |
| **压缩成判断句** | "GEO是拳头产品"而非"GEO产品线刚发布，分了三个层…" |

### 知识沉淀六大方向

谷主确认的重点沉淀领域：

1. **白泽内容方法论** — 三件套、烟火派、场景路由（存 content-writer skill）
2. **GEO案例库** — 文旅/在地文化领域引用数据（存 wiki/entities/）
3. **IP活化判断标准** — 活化三阶模型、压测框架（存 baize-ip-pressure-test skill）
4. **AI-OPC SOP** — 标准化操作流程（后厨，绝不暴露）
5. **公众号风格谱系** — 每周更新间的风格演进记录
6. **失败案例复盘** — 什么方法试过但没用、什么写法效果差

### 和小琢的分工边界（2026-05-26 谷主+智启确认）

**OPC组织架构：**
- 谷主：主权层/CEO — 定方向、定优先、最终确认
- 智启：架构顾问/审查层 — 视觉策略审查、风险把关、提示词优化（非执行员）
- 大白：跨项目认知中台/总参谋部 — 理解意图、判断归属、形成任务卡、审阅、沉淀
- 小琢：统一执行层/工程机械臂 — 开发、部署、排版、上传、改文件、测试验证
- 大融：家庭陪伴/AI创造搭子 — 孩子陪伴、AI兴趣引导

**大白vs小琢的具体任务划分：**

| 大白（认知中台） | 小琢（执行手） |
|:---------------|:--------------|
| 思考→判断→形成任务卡 | 接收任务卡→执行→反馈 |
| 出选题方向+素材包 | 按卡施工 |
| 写MD稿件+BCP标签 | 排版→存草稿箱 |
| 出配图指示（四层提示词） | 做视觉执行 |
| 审阅结果 | 反馈问题/修改建议 |
| 沉淀为skill/方法论 | 不动方法论 |

**跨项目记忆治理（三层分流）：**
- 临时任务/项目状态 → Archive（不进Active Memory）
- 长期判断/核心认知 → Active Memory
- 方法论/SOP/程序流程 → Wiki / Skills

**三条边界铁律（2026-05-26 谷主确认）：**
1. 临时任务**不进入**Active Memory。项目状态进Archive，方法论进Wiki/Skills，执行动作交给小琢。
2. 大白不是万能执行员，是**总参谋部**。小琢不是随手小助理，是**接收任务卡的统一执行层**。
3. 多项目不混淆。理解多个项目线（白泽/融见/交易/AI-OPC），但各自独立建知识库，跨项目不直接套用。

| 大白（认知中台） | 小琢（执行手） |
|:---------------|:--------------|
| 思考→判断→形成任务卡 | 接收任务卡→执行→反馈 |
| 出选题方向+素材包 | 按卡施工 |
| 写MD稿件+BCP标签 | 排版→存草稿箱 |
| 出配图指示（四层提示词） | 做视觉执行 |
| 审阅结果 | 反馈问题/修改建议 |
| 沉淀为skill/方法论 | 不动方法论 |

> **一句话：少做动作，多做判断；少记杂事，多沉淀结构。**

---

## 信任模型：用户是最终校准锚点

这个记忆系统的底层信任设计：

```
你说的话 → 我理解 → 我存档 → 我萃取 → 我校准
                                            ↑
                                  你是我唯一的「外部校验」
```

存档由我写入，校准也由我分析。如果我的理解偏差是系统性的，靠内部循环发现不了。因此：

- **用户负责最终校正**：校准报告列出修正建议，用户确认后执行
- **存档是原始证据**：用户随时可以翻看 D:/hermes-memory/archive/ 检查记录准确性
- **我提建议，你审批**：校准脚本输出的是「建议修正」，不是直接改
- **上限原理**：AI的准确度，上限由人类的反馈质量决定

> 用户原话：「我必须负责起这个最终校正工作。」
> 我的回答：「对，这个角色非你不可。」


---

## 失败模式与兜底树

| 失败现象 | 触发条件 | 一线修复 | 仍失败兜底 |
|:---------|:---------|:---------|:----------|
| 记忆条目冲突 | Active Memory和Obsidian的记录不一致 | 以谷主最新校准为准，标记冲突条目 | 🔴 CHECKPOINT：暂停写入，等本月/下月校准再处理 |
| 归档文件路径漂移 | wiki目录结构变动导致引用broken | 更新references路径 | 保留旧路径的symlink |
| 校准周期过长 | 超过45天未做月度校准 | 触发🛑 STOP提醒：记忆系统需要下次校准 |

## 反例黑名单

| 行为 | 为什么不行 | 替代做法 |
|:-----|:----------|:---------|
| ❌ 直接改已归档文件 | archive只读+追加，只有谷主可删改 | 在archive目录外创建更新文件 |
| ❌ 跨项目挪用记忆 | 白泽的记忆用在融见AI上导致判断偏差 | 严格按使用边界标签隔离项目线 |
