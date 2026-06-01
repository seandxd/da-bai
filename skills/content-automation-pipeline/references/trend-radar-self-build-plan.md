# 白泽趋势雷达·轻量级自建方案

> **创建**：2026-05-15 | **背景**：谷主问趋势雷达→研究后发现没有现成完美工具→决定自建
> **核心策略**：不建Web应用，用Hermes Agent的cron+脚本+Agent分析替代

---

## 📊 现状：已有能力

| 已有组件 | 状态 |
|---------|------|
| ✅ 每日热点监测 cron（6类文化信号） | 每日跑，LLM分析 |
| ✅ bb-browser + 多个site适配器 | 已装，可采热搜 |
| ✅ 品橙旅游 / 36氪 RSS / 头条热榜 | 已验证的数据源 |
| ✅ content-automation-pipeline 流水线 | 完整生产体系 |
| ✅ 飞书推送 | 已配置 |
| ⚡ no_agent 模式（0 Token脚本） | 已验证可用 |

**不用从零建** — 在现有系统上加一个「趋势传感器」即可。

---

## 🗺️ 三阶段实施方案

### 📍 Phase 1 — 脚本级趋势雷达（0 Token，今天可跑）

#### 架构

```
┌─ 数据源（免费API）─────────────────┐
│ • 微博热搜 (weibo.com/ajax/side/hot) │
│ • 百度热搜 (top.baidu.com/board)     │
│ • 头条热榜 (toutiao/hot)             │
│ • 知乎热榜 (bb-browser site zhihu)  │
│ • B站热门 (bb-browser site bilibili) │
│ • 抖音热点 (douyin/hot - bb-browser)│
├──────────────────────────────────────┤
│ ↓ Python脚本聚合 + 去重 + 热度评分   │
├──────────────────────────────────────┤
│ 输出：《白泽趋势雷达日报》            │
│ 结构化：TOP10热榜 + 领域分类 + 趋势标签│
└──────────────────────────────────────┘
```

#### 脚本核心逻辑（Python伪代码）

```python
sources = {
    '微博': fetch_weibo_hot(),    # curl weibo API
    '百度': fetch_baidu_hot(),    # curl baidu API
    '头条': fetch_toutiao_hot(),  # 已有，bb-browser或curl
    '知乎': fetch_zhihu_hot(),    # bb-browser site zhihu/hot
    'B站': fetch_bilibili_hot(),  # bb-browser site bilibili/popular
}

# 各平台数据归一化
all_items = []
for platform, items in sources.items():
    for item in items:
        all_items.append({
            'title': item['title'],
            'platform': platform,
            'rank': item.get('rank', 0),
            'heat': item.get('heat', 'medium')  # 各平台热力值归一化
        })

# 跨平台去重 + 热度累加
# 同一话题出现在多个平台 → 热度加权
merged = merge_by_similarity(all_items, threshold=0.6)

# 输出结构化报告
output_report(merged, top_n=15)
```

#### 运行方式

**方案A**：`no_agent` cron（0 Token，脚本直接输出日报推飞书）
```yaml
name: 白泽趋势雷达日报
script: trend_radar.py
schedule: "30 0 * * *"  # 北京时间 08:30
no_agent: true
deliver: feishu:oc_3712a3837d28ba89407cf61a3cbccdca
```

**方案B**：作为现有「每日热点监测」cron的前置预热（脚本产出→注入Agent prompt）
- 脚本跑完后把数据写入 `/opt/data/content-monitor/trend-radar-YYYY-MM-DD.json`
- Agent加载这份数据作为「今日趋势上下文」

#### 成本
- **Token**：0（脚本模式）
- **网络**：5-8次HTTP请求，< 100KB数据量
- **耗时**：< 30秒

---

### 📍 Phase 2 — Agent级趋势分析

```
脚本产出（原始热榜数据）
     ↓
大白加载trend-radar skill + 原始数据
     ↓
分析维度：
  🔥 即时热点 — 今天必须关注的（跨平台≥3个出现）
  📡 信号趋势 — 3-7天窗口期（持续上升话题）
  📊 冷门潜力 — 被忽视但值得关注的（仅1-2个平台出现但匹配白泽方向）
     ↓
产出：《白泽趋势信号报告》
     ↓
飞书推送 + 素材池自动入库
```

#### 分析规则

| 热度等级 | 判断标准 | 处理 |
|---------|---------|------|
| 🔥 **即时热点** | 跨≥3个平台出现 | 当天考虑追选题 |
| 📡 **信号趋势** | 连续2天以上出现在任意2个平台 | 列入本周选题候选 |
| 📊 **冷门潜力** | 仅1个平台出现 + 与白泽4业务线相关 | 周末方法论文素材 |

#### 成本
- Token：约500 Token/次分析（DeepSeek V4 ≈ 几乎免费）
- 频率：每日1次，随现有热点监测cron执行

---

### 📍 Phase 3 — 生产流水线闭环

```
每日趋势雷达数据
     ↓ 自动写入素材池
素材池新增条目（带「趋势雷达」标签 + 热度评分）
     ↓ 选题推荐Agent扫描
推荐3个备选选题（含热度评分 + 适配度评分）
     ↓ 谷主点头
pipeline自动写稿 → 发布
```

#### 素材池写入格式
```markdown
- [趋势雷达][热点] 标题 | 平台：[微博/百度/头条/知乎/B站/抖音] | 热度：[🔥/📡/📊] | 适配业务：[IP活化/AI共创/品牌新生/文化营造]
```

---

## 🔧 对比：自建 vs 现成工具

| 维度 | 自建（三阶段方案） | 付费工具（新榜/微热点/清博） |
|------|------------------|---------------------------|
| **成本** | 0元（已有主机） | ¥200-3000/月 |
| **数据所有权** | ✅ 完全自持 | ❌ 数据存于第三方 |
| **定制化** | ✅ 可按白泽4业务线过滤 | ❌ 通用行业维度 |
| **系统集成** | ✅ 直接对接现有pipeline | ❌ 需额外开发对接 |
| **落地时间** | Phase 1：1小时 | 注册即可 |
| **深度分析** | Phase 2起有Agent判断力 | 需手动看 |
| **维护** | 需维护API采集（API可能变） | 服务商维护 |

**结论**：两不误。轻量自建Phase 1作为每日0成本雷达，同时保留付费工具作为深度分析的补充数据源。

---

## 🚀 下一步

Phase 1脚本需要谷主点头开始写。具体输出格式可以调，数据源可以加或减，核心框架不变。
