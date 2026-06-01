---
name: baize-token-optimization
description: 白泽token优化方案 — 差分响应+格式路由+预测量缓存。受TokenLess v0.3.0启发，三套模式降低白泽内容流水线的Token消耗和prompt体积。
trigger: token优化、差分响应、格式路由、缓存、压缩、节省Token、降低开销
version: 1.0.0
author: Baize-ZaoWu
license: MIT
metadata.hermes:
  tags: [token, optimization, compression, cache, routing]
  category: baize
  priority: medium
  triggers: [token优化, 差分响应, 格式路由, 缓存, 节省Token, 降低开销]
---

# 白泽Token优化方案

> 受 [TokenLess v0.3.0](https://github.com/TokenFleet-AI/tokenless) 启发 · 作者：TokenFleet-AI
> 核心阅读：`scripts/trend_radar.py`（v2.0升级版） + `scripts/format_router.py`

## 三套模式一览

| 模式 | 来源 | 适用场景 | 预期节省 |
|:----|:-----|:---------|:--------|
| ① **差分响应** | TokenLess Differential Response | 重复性cron任务（热点监测/网站运维） | 高（相同结果时省100%LLM调用） |
| ② **格式路由** | TokenLess Format Router | 不同来源数据进入Agent前的预处理 | 中（prompt体积减少40-60%） |
| ③ **预测量缓存** | TokenLess PredictCache | 趋势雷达/适配器采集的跨天对比 | 中（避免重复采集/分析） |

---

## ① 差分响应模式

### 思路
TokenLess 对重复tool call只发unified diff。白泽对其适配：**数据无变化时不触发Agent分析**。

### 已落地的实现

**趋势雷达（trend_radar.py v2.0）**：
- 每次采集后计算内容指纹（blake2b hash）
- 保存到 `~/.hermes/cache/trend_radar/radar_{date}.json`
- 同时输出结构化摘要到 `latest_summary.json`（含 `changed` 字段）
- 无变化时输出 `[SILENT]` 标记，跳过推送

**每日热点监测（cron prompt）**：
- 第一步读取 `latest_summary.json` 的 `changed` 字段
- 无变化 → 输出 `[SILENT]`，跳过完整Agent分析
- 有变化 → 读取 `diff.added` 了解新增趋势，只聚焦分析新内容

### 可扩展场景

| 场景 | 实现方式 | 优先级 |
|:----|:---------|:------|
| 网站运维 | 记录上次状态，不变则[SILENT] | P1 |
| 每日备份 | 对比文件清单，不变则[SILENT] | P2 |
| 素材池 | 对比新入库数，0新增则[SILENT] | P2 |

### 实现模板
```python
import hashlib, os, json

CACHE_DIR = os.path.expanduser("~/.hermes/cache/trend_radar")
os.makedirs(CACHE_DIR, exist_ok=True)

def save_cache(data: dict) -> None:
    path = os.path.join(CACHE_DIR, f"radar_{date.today().isoformat()}.json")
    with open(path, "w") as f:
        json.dump(data, f, ensure_ascii=False)

def load_previous(offset=1) -> dict | None:
    target = (date.today() - timedelta(days=offset)).isoformat()
    path = os.path.join(CACHE_DIR, f"radar_{target}.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return None

def fingerprint(data: list[str]) -> str:
    raw = "|".join(sorted(data))
    return hashlib.blake2b(raw.encode(), digest_size=8).hexdigest()
```

---

## ② 格式路由模式

### 思路
TokenLess 的 Format Router 分析了JSON结构后选择最优编码（TOON HRV / Enhanced TOON / CJSON）。白泽对其适应：**按数据源类型选择最优的prompt呈现格式**。

### 已落地的实现

**脚本**：`scripts/format_router.py`

| 类型 | 输入 | 输出格式 | 适用源 |
|:----|:-----|:---------|:-------|
| `social` | 短条目列表 | 紧凑编号列表 或 TOON HRV风格 `hot[N]: \| 值1 \| 值2` | 百度热搜、头条热榜、微博热搜 |
| `deep` | 结构化文章 [{title,summary,url}] | 编号+摘要（摘要≤80字） | 36氪文章、人民网报道 |
| `batch` | 批量条目列表 | 去重+排序 `batch[N]: N. [来源] 标题` | 适配器采集结果 |
| `raw` | 原始文本 | 截断（≤1500字、≤30行） | curl直接输出、未结构化的HTML |

**使用示例**：
```bash
# 社会热榜 → 紧凑格式
opencli toutiao hot | python3 format_router.py --type social --compact

# 深度文章 → 摘要格式（最多8条，摘要60字）
cat articles.json | python3 format_router.py --type deep --max-items 8 --max-summary 60

# 原始数据 → 安全截断
curl -s http://culture.people.com.cn/ | python3 format_router.py --type raw
```

### 格式对比

相同数据在不同格式下的token消耗对比：

```
❌ 原始JSON（380 tokens）：
[{"title":"文化IP收藏卡赛道升温","summary":"完成近千万级融资"},
 {"title":"濮院古镇电竞+破圈","summary":"50个竞技点位"}]

✅ social紧凑格式（120 tokens）：
hot[2]: 文化IP收藏卡赛道升温 | 濮院古镇电竞+破圈

✅ deep摘要格式（180 tokens）：
1. 文化IP收藏卡赛道升温
   完成近千万级融资
2. 濮院古镇电竞+破圈
   50个竞技点位
```

**原则**：
- 进入Agent分析的prompt优先使用格式路由处理
- 社会热榜类用 `--compact`（比标准格式省50%+ token）
- 深度内容类用摘要截断（比全文省80%+ token）

---

## ③ 预测量缓存模式

### 思路
TokenLess 用 LRU + blake3 对重复压缩操作做缓存。白泽对其适应：**跨天趋势缓存，避免重复采集和分析**。

### 已落地的实现

趋势雷达的缓存文件结构：
```
~/.hermes/cache/trend_radar/
├── radar_2026-05-30.json   # 完整数据（保留7天）
├── radar_2026-05-29.json
└── latest_summary.json     # 最新摘要（固定路径，供其他模块读取）
```

latest_summary.json 格式：
```json
{
  "date": "2026-05-30",
  "changed": true,
  "total_items": 33,
  "categories": {"AI/科技": 4, "创业/商业": 2, "社会/民生": 1},
  "diff": {
    "added": ["新增标题1", "新增标题2"],
    "gone": ["消失内容1"],
    "kept": ["持续关注内容"]
  },
  "cross_source": ["跨源热词1", "跨源热词2"]
}
```

### 对比量变化检测

趋势雷达对比新旧两天数据，输出：
- 🆕 **新增**：今日出现、昨日没有的热词（前10条）
- 📉 **消失**：昨日有、今日消失的热词（前10条）
- 🔄 **持续**：两天都出现的热词（前10条）

Agent分析层可以据此聚焦处理新变化，不需要重新分析全部数据。

---

## 三模式的协作关系

```
趋势雷达（采集+缓存）
   │
   ├─→ 变化检测（差分响应）
   │     ├─ 有变化 → 格式路由处理 → Agent分析 → 推送
   │     └─ 无变化 → [SILENT] 跳过整个链
   │
   └─→ 缓存写入（预测量缓存）
         └─→ 下次检测时读取对比
```

---

## 未来扩展

| 方向 | 灵感来源 | 可行性 |
|:----|:---------|:-------|
| 语义感知压缩 | TokenLess Semantic-Aware Compression | 中 — 需embedding模型 |
| MCP服务器 | TokenLess MCP Server（7 tools） | 高 — 可直接集成现有Hermes |
| LRU + blake3缓存 | TokenLess PredictCache | 高 — 120行Rust，纯逻辑无依赖 |
| 命令改写（RTK） | TokenLess Command Rewriting | 低 — 依赖外部RTK二进制 |

---

## 参考

- TokenLess 仓库：https://github.com/TokenFleet-AI/tokenless
- RTK 仓库：https://github.com/TokenFleet-AI/rtk
- 趋势雷达脚本：`scripts/trend_radar.py`
- 格式路由脚本：`scripts/format_router.py`
- debug-hermes skill：pydantic_core修复等运维知识
- 档案馆索引：`references/skill-archive-index.md` — 已封存至D盘的59个skill清单


---

## 失败模式与兜底树

| 失败现象 | 触发条件 | 一线修复 | 仍失败兜底 |
|:---------|:---------|:---------|:----------|
| 差分响应失效 | 模型不支持条件输出 | 退回全量响应模式 | 标注「不兼容，已回退」 |
| 格式路由匹配错误 | 输出格式和场景不匹配 | 用默认格式重试 | 回退到无格式优化版本 |

## 反例黑名单

| 行为 | 为什么不行 | 替代做法 |
|:-----|:----------|:---------|
| ❌ 对所有内容用同一token策略 | 不同场景最优压缩率不同 | 按场景路由选优化模式 |
