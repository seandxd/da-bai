# 白泽官网 v2 首页架构（2026-05-25）

> 基于智启的修改意见落地，已验证为**可成交的业务首页**结构。
> 适用于：文化咨询 / IP运营 / AI内容服务类品牌官网首页。

---

## 九段式首页架构

```
┌─────────────────────────────────────┐
│  1. HERO 首屏                        │
│     定位标签 + 核心主标题 + 副标题    │
│     双CTA按钮(诊断/方法论) + 视觉SVG  │
├─────────────────────────────────────┤
│  2. 痛点区 (Pain Points)             │
│     标题: "很多地方不是没有文化…"      │
│     4张痛点卡片 + 结论句              │
│     背景: 白色, 区分Hero              │
├─────────────────────────────────────┤
│  3. 服务体系 (Services)              │
│     4张服务卡片 (2×2 grid)           │
│     每张: SVG图标 + 名称 + 描述       │
│           + 交付清单 (ul.deliverables)│
│     待更新项目标 "待更新" badge       │
├─────────────────────────────────────┤
│  4. 方法论 (Methodology)             │
│     深色背景 (墨黑) 凸显差异          │
│     四步流程: 判断→入口→关系→资产      │
│     底部金句收尾                      │
├─────────────────────────────────────┤
│  5. 应用场景 (Scenarios)             │
│     6张场景卡片 (3×2 grid)           │
│     每张: 极小SVG图标 + 场景名称       │
├─────────────────────────────────────┤
│  6. 案例观察 (Cases)                 │
│     3张案例卡片 (带颜色背景头)         │
│     底部说明: "部分项目处于合作与筹备…" │
├─────────────────────────────────────┤
│  7. 关于白泽 (About)                 │
│     左侧: 品牌故事 + 创始人金句        │
│     右侧: 4个数据锚点 (2×2)           │
│     背景: 白色                       │
├─────────────────────────────────────┤
│  8. CTA转化区                        │
│     深色背景(墨黑渐变) + 核心问题      │
│     双按钮: 邮件咨询 + 微信搜索        │
├─────────────────────────────────────┤
│  9. Footer                           │
│     全导航链接 + 版权 + 微信引导       │
└─────────────────────────────────────┘
```

---

## 设计规范 (v2)

### 配色

| Token | 色值 | 用途 |
|:------|:----|:-----|
| `--gold` | #C9A96E | 白泽金 · 主色，按钮/强调/图标 |
| `--gold-dark` | #B8913E | 金色Hover态 |
| `--gold-light` | #E8D8B0 | 金色浅色块背景 |
| `--brown` | #8B5E3C | 深棕 · 辅色 |
| `--ink` | #1A1A1A | 墨黑 · 深色背景/CTA区 |
| `--ink-light` | #2D2D2D | 正文主色 |
| `--slate` | #6B7B8D | 青灰 · 辅助文字 |
| `--warm-white` | #FDF8F3 | 暖白 · 全局背景 |
| `--card-bg` | #FAF6F0 | 卡片背景 |
| `--border` | #E8E0D0 | 边框色 |

### 字体

- **标题**: Noto Serif SC (serif, 衬线)
- **正文**: Noto Sans SC (sans-serif)
- Google Fonts CDN 加载: `family=Noto+Serif+SC:wght@400;600;700&family=Noto+Sans+SC:wght@400;500;700`

### 视觉约定

- 所有图标用 **内联SVG**（避免 emoji / 外链图片 / iconfont）
- Logo: SVG环形徽章 + 文字"白泽造物"
- Hero视觉: 同心圆 + 十字线 + 散点（抽象→文化+AI）
- 动效: fadeInUp on scroll (IntersectionObserver), 卡片 hover translateY(-2~4px)
- 导航: 固定+毛玻璃(backdrop-filter: blur), 移动端汉堡菜单

---

## 全站导航同步

跨页面更新导航时，不同文件的HTML写法可能不一致：

| 文件 | 属性引号 | 示例 |
|:----|:---------|:-----|
| index.html | 双引号 | `<a href="/services.html">` |
| services.html | 双引号 | `<a href="/services.html">` |
| cases.html | 双引号 | `<a href="/services.html">` |
| about.html | 双引号 + 换行 | 多行格式 |
| blog/index.html | **无引号** | `<a href=/>首页</a>` |
| blog/article | 双引号 | `<a href="/">首页</a>` |

**更新策略**: 用 Python 逐个文件精确匹配替换（sed 处理多行和多引号风格容易出错）。

### 导航项（7项）

```
首页 · 服务 · 方法论 · 案例观察 · 文章 · 关于 · 联系我们
```

- "方法论"、"关于"、"联系我们" → 首页锚点 (`/#methodology`, `/#about`, `/#contact`)
- 非首页页：链接到 `/#methodology` 等

---

## 部署验证清单

```bash
# 1. HTTP 状态
curl -sI https://bz.yuxiuai.cn | head -1

# 2. 页面大小
curl -s https://bz.yuxiuai.cn | wc -c

# 3. 关键区块存在
curl -s https://bz.yuxiuai.cn | grep -c 'section-title\|hero\|pain-section\|services-grid\|method-section\|scenarios-grid\|cases-grid\|about-section\|cta-section'

# 4. 导航项完整
curl -s https://bz.yuxiuai.cn | grep -oP '(?<=>)[^<]*(?=</a>)' | grep -E '首页|服务|方法论|案例观察|文章|关于|联系我们'

# 5. 其他页面 200
for p in services.html cases.html about.html blog/; do
  curl -sI "https://bz.yuxiuai.cn/$p" | head -1
done

# 6. GEO文件
curl -s https://bz.yuxiuai.cn/llms.txt | head -3
curl -s https://bz.yuxiuai.cn/sitemap.xml | grep -c 'loc'

# 7. JSON-LD
curl -s https://bz.yuxiuai.cn | grep 'schema.org' | wc -l
```

---

## 迭代记录

| 日期 | 版本 | 变更 |
|:----|:-----|:-----|
| 2026-05-21 | v1 | 首次改版：字体+CTA+JSON-LD+llms.txt |
| 2026-05-25 | **v3** | Nowill Design 灵感改版：Hero新增交付标签行+数字信任带·服务每项加交付词标签·案例绑定服务线badge·About时间线 |

### v2 变更清单

- [x] Hero: 新主标题 + SVG徽标视觉 + 双CTA
...

### v3 变更清单（Nowill Design 启发 · 2026-05-25）

- [x] **Hero 交付标签行**: 6个具体交付词标签（IP活化诊断·AI内容生产·品牌叙事重塑·GEO优化·数字展陈·文化营造） — 像Nowill的"React/Node.js/OpenAI"标签
- [x] **Hero 数字信任带**: 4个数字锚点（4业务·6场景·GEO拳·∞可能性） — 像Nowill的"260+ projects"数据行
- [x] **服务交付词标签**: 每项服务新增4个具体的交付词badge（如IP活化→IP价值诊断·数字故事卡·老街口述史·村标IP化） — 像Nowill每项服务的4个技术关键词
- [x] **案例绑定服务线**: 每个案例卡片新增`service-badge`标签，明确该案例属于哪条业务线（IP活化/品牌新生/AI共创） — 像Nowill的"案例→奖项→服务线"三绑定
- [x] **About时间线**: 新增2024-2026能力扩展路径，从成立到流水线全自动 — 像Nowill的2010-2026时间线
- [x] **CTA简化**: 去掉"是否"的疑问语气，改为肯定句
- [x] 服务体系: 4卡片 + 数字展陈标"待更新"
- [x] 方法论: 四步模型深色区块（新增区块）
- [x] 应用场景: 6卡片（新增区块）
- [x] 案例观察: 3卡片 + 诚实措辞
- [x] 关于白泽: 品牌故事 + 创始人金句
- [x] CTA: 深色区 + 双转化按钮
- [x] 导航: 7项统一更新（6个文件）
- [x] sitemap/llms.txt: GEO文件同步更新
- [x] 全站所有页面导航栏同步
- [x] 案例页措辞更新（"部分项目处于合作与筹备阶段"）
