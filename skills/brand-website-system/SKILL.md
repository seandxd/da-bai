---
name: brand-website-system
description: 白泽品牌官网设计与优化系统。基于AI设计智能生成品牌设计系统、配色方案、字体搭配、UX规范，落地到品牌官网的迭代。含GEO前置设计优化原则。v2.0新增：外部设计灵感三步提取法、白泽设计系统SKILL.md、三参数控制系统。
trigger: "官网、网站、官网优化、bz.yuxiuai.cn、品牌网站、品牌官网、设计系统、landing page、落地页、UI/UX、前端、网页设计、品牌视觉数字化"
version: 2.0.0
author: Da-Bai
license: MIT
metadata.hermes:
  tags: [brand, website, design, ui-ux, geo, baize]
  category: baize
  priority: medium
  triggers: [官网, 网站优化, bz.yuxiuai, 品牌网站, 设计系统, 落地页, ui-ux-pro-max]
---

# 白泽品牌官网设计与优化系统

## 与相关技能的关系

| 技能 | 分工 | 协作方式 |
|:----|:-----|:---------|
| **brand-website-system**（本skill） | 品牌官网的**设计系统 + 视觉规范 + 页面结构** | 入口，统筹全流程 |
| **baize-geo** | GEO审计、llms.txt、结构化数据、**AI搜索引擎可见度** | 设计完成后，跑GEO审计 |
| **lovart-design-agent** | 官网配图/海报/视觉素材的出图 | 按设计系统生成配图素材 |
| **content-automation-pipeline** | 文章内容同步到官网blog | 内容侧联动 |

---

## 核心工具：ui-ux-pro-max-skill

[ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) 是给AI助手用的UI/UX设计智能体（设计知识库），由 NextLevelBuilder 开发，22K+ stars。

### 能力清单

| 模块 | 数量 | 用途 |
|:----|:----:|:-----|
| UI风格库 | 67种 | 匹配品牌调性选风格（中式、极简、国潮等） |
| 配色方案库 | 161个 | 生成品牌色板，含WCAG AA无障碍校验 |
| 字体搭配库 | 57种 | 正文字体+标题字体+Google Fonts链接 |
| 产品类型映射 | 161种 | 匹配品牌/咨询/文化类网站的标准模式 |
| UX指南 | 99条 | 交互规范、响应式断点、可访问性 |
| 技术栈适配 | 10+ | React/Vue/Next.js/Tailwind 等代码输出 |

### v2.0 旗舰功能：Design System Generator

输入一段品牌描述，自动输出完整设计系统：

```
┌──────────────────────────────────────────────────┐
│  1. 行业模式匹配                                  │
│     → 文化品牌/咨询服务/创意机构 的最佳模式         │
├──────────────────────────────────────────────────┤
│  2. 风格推荐                                      │
│     → Soft UI / Minimal / Editorial / Earthy      │
├──────────────────────────────────────────────────┤
│  3. 配色调色板                                    │
│     → 主色 + 辅色 + CTA色 + 背景色 + 文字色       │
│     → 附带无障碍对比度校验结果                     │
├──────────────────────────────────────────────────┤
│  4. 字体系统                                      │
│     → 标题字体 + 正文字体 + Google Fonts 链接     │
├──────────────────────────────────────────────────┤
│  5. 关键交互效果                                  │
│     → 动画时长 + 悬停状态 + 过渡曲线               │
├──────────────────────────────────────────────────┤
│  6. 避坑指南（Anti-patterns）                      │
│     → 该风格不应该出现的颜色/字体/动效              │
├──────────────────────────────────────────────────┤
│  7. 交付前Checklist                               │
│     → 响应式断点 / 焦点状态 / 对比度 / 动效偏好    │
└──────────────────────────────────────────────────┘
```

---

## 白泽品牌设计系统（官方参考）

### 品牌定位
- **名称**：白泽造物（杭州）数字文化有限公司
- **slogan**：在地文化 IP 活化伙伴
- **核心价值**：让文化资源变成可持续运营的内容资产
- **调性**：东方智慧 × 现代科技 · 不追求流量，追求定义权

### 当前官网（bz.yuxiuai.cn）状态（v2 — 2026-05-25）

| 维度 | 现状 | 建议方向 |
|:----|:-----|:---------|
| 页面数 | 首页(v2) + services + cases + about + blog×2 | 案例详情页、服务详情页 |
| 设计系统 | ✅ 已定义（v2规范：白泽金#C9A96E + 墨黑#1A1A1A + 暖白#FDF8F3） | 扩展组件库 |
| 配色 | ✅ 白泽金 + 深棕 + 墨黑 + 青灰 + 暖白 | — |
| 字体 | ✅ Noto Serif SC + Noto Sans SC（Google Fonts） | — |
| 响应式 | ✅ 适配移动端（汉堡菜单） | 375/768/1024/1440全覆盖 |
| CTA转化 | ✅ Hero双按钮 + 底部CTA区 | — |
| 导航 | ✅ 7项统一（含方法论/案例观察/关于） | — |
| 方法论区块 | ✅ 新增（深色区四步模型） | — |
| SEO结构化 | ✅ JSON-LD + llms.txt + sitemap | — |
| 动画交互 | ✅ fadeInUp + hover动效 | — |
| 全站导航统一 | ✅ 6个文件同步 | — |
| 数字展陈服务 | ✅ 已上线（标注"待更新"） | 等谷主整理案例后补充 |
| **v3 Nowill版（2026-05-25）** | ✅ 已上线 | Hero标签行·服务交付标签·信任数字带·案例服务绑定·时间线·精简CTA |
| **v4 Parallax+旗舰高亮（2026-05-30）** | ✅ 已上线 | Taste-Skill启发：Hero三层视差滚动 + 旗舰服务「IP活化」金色标注 |

---

## 首页改版 · v3 Nowill 版（2026-05-25）

> **来源**：谷主分享公众号文章「小墨分析Nowill Design官网」，从中提取7个设计决策落地到白泽官网。
> **参考文件**：`references/nowill-design-analysis.md`（详细分析+对标表格）

### 7个设计决策框架（可复用为任何品牌网站的设计审计清单）

当需要评估或重构一个品牌官网时，用以下7个维度逐项检查：

| # | 维度 | 自检问题 | Nowill示例 | 白泽v3落地 |
|:-:|:-----|:---------|:-----------|:-----------|
| 1 | **Hero有交付感** | 访客3秒内能判断"你能帮我做什么"？ | "FULL STACK × AI STUDIO" + 6个技术标签 | 新增6个交付标签（IP诊断·AI漫剧·GEO优化等） |
| 2 | **服务是边界不是菜单** | 每条服务是否落到具体交付物？数量有限（≤6）？ | 6条线，每条4个技术词 | 每服务新增4个交付标签 |
| 3 | **信任前置** | 社会证明（客户/数字/奖项）是否在首屏可见？ | 260+项目·30+品牌客户·横排Logo墙 | Hero新增数字带（4体系·6场景·GEO·∞） |
| 4 | **案例证明能力跨度** | 案例是否展示了"能做不同难度的事"？ | 珠宝电商 + DHL物流系统 | 案例绑定服务标签（IP活化·品牌新生·AI共创） |
| 5 | **可验证的荣誉** | 奖项/荣誉是否绑定具体项目？ | Awwwards→Audi Q2 Taiwan | （待有真实客户奖项后扩展） |
| 6 | **时间线证明专注** | About区是否有能力扩展路径？ | 2010→2014→2017→2020→2024→2026 | 新增时间线（2024系统搭建→2025方法论→2026全自动） |
| 7 | **CTA自信不废话** | 结尾句是否像一个人说的，不是营销文案？ | "Let's build something meaningful." | "你的地方文化，也值得被重新讲述。" |

### v3 首页结构变化（相对于v2）

| 模块 | v2 | v3 变动 |
|:----|:---|:--------|
| **Hero标题** | "让在地文化成为可持续运营的内容资产" | "让在地文化重新被看见，成为可持续运营的内容资产" |
| **Hero描述** | 较长版本 | 精炼为"白泽不做'多发几篇内容'..." |
| **Hero交付标签** | ❌ 无 | ✅ 新增6个金色胶囊标签 |
| **Hero信任数字** | ❌ 无 | ✅ 新增（4业务体系·6场景·GEO·∞可能性） |
| **服务区** | 抽象描述+交付清单 | ✅ 每服务新增4个金色交付标签 |
| **案例区** | 标签+标题+描述 | ✅ 新增 service-badge 标签绑定服务线 |
| **About** | 故事+金句+数字 | ✅ 新增时间线（2024-2026能力扩展路径） |
| **CTA** | "是否也值得被重新讲述？" | 去掉问号："也值得被重新讲述。" |

### 部署方式

```bash
# 正确的SSH方式 - 使用密钥（不用密码）
# 服务器: 47.93.89.1, 用户: root, 密钥: ~/.ssh/id_hermes
# 网站根目录: /var/www/baize/（注意不是 /var/www/bz.yuxiuai.cn/）

# 构建后通过SCP上传：
scp -i ~/.ssh/id_hermes index.html root@47.93.89.1:/var/www/baize/index.html

# 替换前备份：
ssh -i ~/.ssh/id_hermes root@47.93.89.1 "cp /var/www/baize/index.html /var/www/baize/index.html.bak.\$(date +%Y%m%d_%H%M)"

# 修正权限：
ssh -i ~/.ssh/id_hermes root@47.93.89.1 "chown nginx:nginx /var/www/baize/index.html"

# 验证线上效果：
curl -sI https://bz.yuxiuai.cn/ | head -1
curl -s https://bz.yuxiuai.cn/ | grep "期望内容"
```

> **⚠️ 路径陷阱**：不是 `/var/www/bz.yuxiuai.cn/`（该路径不存在）。正确路径是 `/var/www/baize/`。
> **⚠️ 认证方式**：用 `~/.ssh/id_hermes` 密钥，不是密码。密码仅给小琢用。

### 部署后GEO验证清单

```bash
# 1. 文件可达
curl -sI https://bz.yuxiuai.cn/llms.txt | head -1  # 应200
curl -sI https://bz.yuxiuai.cn/sitemap.xml | head -1  # 应200
curl -sI https://bz.yuxiuai.cn/robots.txt | head -1  # 应200

# 2. AI爬虫权限
curl -s https://bz.yuxiuai.cn/robots.txt | grep -c 'User-agent: GPTBot'  # 应>0
curl -s https://bz.yuxiuai.cn/robots.txt | grep -c 'Allow: /'  # 应>0

# 3. 结构化数据
curl -s https://bz.yuxiuai.cn/ | grep -c 'schema.org'  # 应>0

# 4. 关键区块
curl -s https://bz.yuxiuai.cn/ | grep -c 'section-title'  # 应>5
curl -s https://bz.yuxiuai.cn/ | grep -c '<nav>'  # 应>0
curl -s https://bz.yuxiuai.cn/ | grep -c '<h1'  # 应=1

# 5. 新功能验证（v3 Nowill版）
curl -s https://bz.yuxiuai.cn/ | grep -c 'hero-tag'  # 交付标签
curl -s https://bz.yuxiuai.cn/ | grep -c 'service-delivery-tag'  # 服务交付词
curl -s https://bz.yuxiuai.cn/ | grep -c 'about-timeline'  # 时间线
curl -s https://bz.yuxiuai.cn/ | grep -c 'hero-numbers'  # 信任数字带
```

> **注意**：`geo audit` 命令在Windows上因PyTorch依赖问题超时，手动验证更可靠。

---

## 工作流程

### 新建品牌官网 / 大规模改版

```
1. 加载 brand-website-system skill
2. 加载 ui-ux-pro-max 知识（本skill含设计提示词模板）
3. 输入品牌描述 → 调用 Design System Generator
4. 输出设计系统：配色/字体/模式/组件
5. 人类设计师/开发者确认
6. 落地实现 → 生成页面代码
7. 加载 baize-geo skill → 跑GEO审计
8. 迭代
```

### 首页改版（已验证的九段式架构）

> **v2版**（2026-05-25前）：下方九段结构
> **v3 Nowill版**（2026-05-25新增）：见「首页改版 · v3 Nowill版」章节，7个设计决策框架可复用为品牌官网审计清单。

#### ⚠️ 铁律：首页服务区必须与服务页完全对齐

当顾问/外部方案提供替代服务名称和描述时：

1. **参考方案中提取结构、痛点、CTA等**（这些是独立的，可借鉴）
2. **但服务区（服务名称、描述、交付清单）必须保持与 services.html 完全一致**
3. 不一致的表现：首页写"IP活化诊断"而服务页写"IP活化" → 访客困惑，以为进了两个网站
4. **修正方法**：顾问的替代服务名称 → 放入参考文件归档（未来迭代时考虑），当前首页直接复制 services.html 的四个卡片内容
5. 检查清单：首页发布前 grep 服务区的每个 `h3` 文本，确保跟 services.html 四个 card 的标题逐字匹配

适用于文化咨询/IP运营类品牌首页，追求**从浏览到信任到转化**的完整链路。

```
九段结构（自上而下）：
┌─ 1. Hero首屏 ─────────────────────────────┐
│  定位标签 + 核心主标题 + 副标题 + 双CTA     │
│  + 抽象SVG视觉（非emoji/非图片）             │
├─ 2. 痛点区 ────────────────────────────────┤
│  标题"很多地方不是没有文化…"                 │
│  4个痛点卡片 + 结论句（白色背景区分Hero）     │
├─ 3. 服务体系 ──────────────────────────────┤
│  4服务卡片(2×2) + 交付清单 + 待更新 badge   │
├─ 4. 方法论（深色背景区） ──────────────────┤
│  四步模型: 判断→入口→关系→资产               │
│  底部金句收尾                                │
├─ 5. 应用场景 ──────────────────────────────┤
│  6场景卡片(3×2)，极小SVG+场景名              │
├─ 6. 案例与观察 ────────────────────────────┤
│  3案例卡片 + 诚实说明("部分项目处于合作…")   │
├─ 7. 关于我们 ──────────────────────────────┤
│  品牌故事 + 创始人金句 + 数据锚点             │
├─ 8. CTA转化区（深色背景） ─────────────────┤
│  核心问题 + 双按钮(邮件+微信)                │
├─ 9. Footer ───────────────────────────────┤
│  全导航 + 版权 + 微信引导                    │
└──────────────────────────────────────────────┘
```

参考 `references/baize-homepage-v2-architecture.md` 获取详细设计规范、配色token和部署验证清单。

### 日常小优化

```
1. 加载 brand-website-system skill
2. 读取 bz.yuxiuai.cn 当前页面
3. 用 ui-ux-pro-max 的 UX 指南逐条检查
4. 列出优化项
5. 逐项修复
```

---

## 设计Prompt模板（用于ui-ux-pro-max）

### 通用品牌网站

```
Build a landing page for [品牌名], a [行业] brand focused on [核心业务].
The brand tone is [调性关键词].
Target audience: [目标人群].
Key message: [核心信息].
Conversion goal: [转化目标].
Brand colors/mood: [提示/留空让AI生成].
```

### 白泽专用

```
Build a landing page for 白泽造物 (Baize ZaoWu), a cultural brand 
specializing in local cultural IP activation (在地文化IP活化).

The brand tone is: 东方智慧 × 现代科技, elegant yet approachable.
Target audience: cultural institutions, local governments, heritage 
project operators in China.
Key message: 让文化资源变成可持续运营的内容资产.
Conversion goal: 咨询/合作意向提交, 案例展示浏览.
Brand context: Baize (白泽) is a mythical creature in Chinese mythology 
that knows all things — symbolizing AI-powered cultural insight.

Avoid: neon colors, heavy gradients, AI-purple/pink themes,
overly technical/futuristic aesthetics.
Prefer: natural earth tones, ink-wash inspired aesthetics, 
warm whites, subtle gold accents.
```

### v4 Parallax+旗舰高亮（2026-05-30 · Taste-Skill启发）

> **来源**：GitHub 22K⭐项目 Taste-Skill（Leonxlnx/taste-skill）—— 用 SKILL.md 让AI编码工具生成的前端界面不再模板化。
> **参考文件**：`D:/hermes-misc/baize-design-system/SKILL.md`（白泽设计系统 SKILL.md，供AI编码工具自动加载）

#### v4 改动（相对于v3）

| 模块 | v3 | v4 变动 |
|:----|:---|:--------|
| **Hero背景层** | 静态径向渐变 `::before` | ✅ 新增 `.hero-layer-bg` 独立层，视差滚动0.15x速度 |
| **Hero视觉SVG** | 随页面滚动 | ✅ 包装为 `.hero-layer-visual`，视差滚动0.3x速度（中景） |
| **服务区IP活化** | 标准卡片，与其他3张无区别 | ✅ 新增 `.service-card.featured` 样式：金色边框+金色顶部渐变线+`✦ 核心能力`徽标（金色渐变底白字）+ 略大图标 |

⏳ 文件路径：`C:\Users\seanjob\AppData\Local\hermes\baize-index-v4-parallax.html`
⏳ SSH 47.93.89.1:22 不通，恢复后执行部署（见上文部署流程）

---

## 外部设计灵感提取流程（v4新增 · Taste-Skill启发）

> **核心原则**：任何外部设计灵感进入白泽系统后，必经**三步提取**——不是复制，是拆掉重建。

### 三步提取法

```
外部设计参考
    ↓
① 提炼原则 —— 抽象出底层逻辑，不参考具体样式
    ↓
② 映射调性 —— 用白泽设计系统重新实现
    ↓
③ 落地代码 —— 只增不减，保持品牌一致
    ↓
白泽化产出
```

#### Step 1：提炼原则

看完参考后，问三个问题：

| 问题 | 提取什么 | 不提取什么 |
|:-----|:---------|:-----------|
| 它解决了什么设计问题？ | 解决"AI模板化"→三参数控制 | 具体颜色/字体 |
| 背后的设计逻辑是什么？ | 动效分层（背景慢/文字正常） | 具体CSS代码 |
| 这个思路对白泽的价值？ | "把偏好固化到一次配置"→SKILL.md | 具体标签文本 |

**Taste-Skill例子——提取vs不提取：**

| ❌ 不提取 | ✅ 提取 |
|:----------|:--------|
| 复制配色/参数值/代码 | 抽象出"三参数控制设计风格"理念 |
| 模仿它的Hero布局 | 学到了动效分层（背景/中景/前景不同速度） |
| 照搬参数命名 | 学到"把设计偏好从每次对话中抽出来→一次配置永久生效" |

#### Step 2：映射白泽调性

| 参考理念 | 白泽化映射 |
|:---------|:-----------|
| 三参数控制 | DESIGN_VARIANCE（布局非对称度）/ MOTION_INTENSITY（动效层级）/ VISUAL_DENSITY（信息密度）——参数值对应白泽"静气"调性 |
| 动效分层 | 背景0.15x / 中景0.3x / 文字1x → 仅Hero区生效，保持"静态才是常态" |
| 设计偏好一次配置 | baize-design-system SKILL.md → 包含配色token/字体/间距/禁用清单/组件规范/写作语气 |

#### Step 3：落地代码

| 原则 | 做法 |
|:-----|:------|
| 增量修改 | 改具体模块不改整体——不重构，只优化 |
| 最小动效 | 只加在最需要层次感的地方（Hero），其余保持原样 |
| 品牌对齐 | 所有新增CSS变量复用已有设计token，不引入新配色/新字体 |
| 移动端安全 | 新增效果在移动端自动关闭（视差→`display:none`） |
| 可验证 | 每步改完后 grep 验证CSS类名和HTML结构一致性 |

**触发时机**：谷主分享外部链接（公众号文章/GitHub项目/设计网站）并说"看看这个怎么用"时，自动走此流程。

---

## 白泽设计系统 SKILL.md

> **位置**：`D:/hermes-misc/baize-design-system/SKILL.md`
> **用途**：供AI编码工具（Cursor/Claude Code/Codex/Windsurf/Copilot）自动加载，确保新页面设计不偏离品牌调性。

| 章节 | 内容 |
|:----|:-----|
| Design Tokens | 完整配色/字体/间距/阴影系统 |
| 禁用清单 | 反AI模板化（三等宽、AI紫、emoji图标、行业黑话） |
| 三参数控制 | DESIGN_VARIANCE / MOTION_INTENSITY / VISUAL_DENSITY |
| 页面结构指南 | 首页九段式 + SVG规范 + 交付标签 + 深色背景区 |
| 组件系统 | 按钮/卡片/信任数字带样式 |
| 写作语气指南 | 品牌名称/措辞/金句模板/落款规范 |
| 品质自检 | A/B/C三级评分标准 |

**部署计划**：SSH恢复后上传到 `/var/www/baize/SKILL.md`（网站根目录），AI工具自动发现。

---

## 参考文件

- `references/nowill-design-analysis.md` — Nowill Design 官网分析 × 白泽网站重构参考（2026-05-25更新）。Nowill的7个设计决策（服务非菜单是边界、奖项绑定项目、时间线摊开等），以及白泽网站各模块的具体重构建议。

| 文件 | 内容 |
|:----|:-----|
| `references/baize-website-audit-2026-05.md` | 当前白泽官网(bz.yuxiuai.cn)的完整审计报告 |
| `references/baize-homepage-v2-architecture.md` | v2首页九段式架构 + 设计规范 + 部署验证清单 |
| `references/nowill-design-analysis.md` | Nowill Design官网分析 × 白泽网站v3重构参考 |
| `references/taste-skill-design-analysis.md` | **Taste-Skill (22K⭐) 分析 × 三参数设计控制系统 × 白泽v4落地（2026-05-30新增）** |

---

## 实践注意事项

### 增量交付（谷主偏好）

谷主偏好「分步交付、快速验证」——每次改动只做一步，验证通过后再推进下一步。当用户说"今天先走第一步"或类似指示时：
1. 只做明确指定的范围（如"重做首页"，别顺手重写所有页面）
2. 边界清晰，不溢出到未确认的部分
3. 完成后续再请示下一步

### 全站导航同步

大规模改版时，首页导航变更需要同步到所有其他页面。不同文件的HTML写法可能不一致：

| 文件 | 属性引号 | 处理方式 |
|:----|:---------|:---------|
| index.html | 双引号 | sed / Python直接替换 |
| services/cases | 双引号 | sed / Python直接替换 |
| about.html | 双引号+多行 | Python精确匹配（sed无法处理跨行） |
| blog/ | 无引号 | 需要匹配无引号版本 |

**策略**：先同一替换services/cases（简单），再用Python逐个处理blog/*等带不同引号风格的文件。替换后 grep "新导航项名称" 验证所有文件。

### 图标约定

- 所有图标用 **内联SVG**（零外链、零emoji、不依赖iconfont CDN）
- SVG图标风格：几何线条 + 金色描边 + 同色系填充
- Logo用SVG环形徽章 + 文字，不要纯文字

---

## 配合 baize-geo 的前置原则

品牌官网的设计直接影响**GEO（生成式引擎优化）** 效果。AI搜索引擎（ChatGPT/DeepSeek/Kimi/Perplexity）评估网页时会考量：

| GEO维度 | 设计影响 |
|:--------|:---------|
| 页面加载速度 | 避免过度动画/大图，优化CSS |
| 语义化HTML | 正确使用 h1-h6 / article / nav / section |
| 结构化数据 | 设计阶段预留 JSON-LD 插槽 |
| 内容可读性 | 字体大小、行高、对比度 ≥ WCAG AA |
| 视觉信任度 | 专业设计提升 AI 引用权重 |
| 移动端友好 | 响应式是底线 |

> **核心原则：** GEO 不是设计做完后补的，而是设计系统里内置的。配色/字体/布局决策时就要兼顾 AI 搜索引擎的可解析性。


---

## 失败模式与兜底树

| 失败现象 | 触发条件 | 一线修复 | 仍失败兜底 |
|:---------|:---------|:---------|:----------|
| 设计灵感提取后无法适配 | 找到的外部参考和品牌自身系统不兼容 | 只提取设计原则和配色逻辑，不直接复刻视觉 | 🛑 STOP：放弃该灵感，回退到设计系统已有方案 |
| Taste-Skill三参数调优过头 | DESIGIN_VARIANCE/MOTION/VISUAL参数设置后页面不协调 | 每次只调一个参数，调完预览效果 | 回滚到上一个commit的参数设置 |

## 反例黑名单

| 行为 | 为什么不行 | 替代做法 |
|:-----|:----------|:---------|
| ❌ 用AI紫/三等宽/emoji图标 | 禁用清单明确禁止 | 用品牌色板中定义的颜色 |
| ❌ 直接套用外部网站源码 | 版权和兼容性问题 | 提取设计理念后用自己的组件重写 |
