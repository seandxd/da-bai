---
name: ui-ux-pro-max
description: "UI/UX设计智能体——为AI助手注入专业设计师的判断力。内置67种UI风格、161个调色板、57种字体搭配、99条UX指南、161条行业推理规则。适用于网站/H5/小程序/落地页的设计规范生成和代码实现。"
trigger: "ui-ux-pro-max、设计系统、UI风格、配色方案、字体搭配、落地页设计、网站改版、品牌视觉、UX指南、设计规范、前端设计"
version: 1.0.0
author: Da-Bai
license: MIT
metadata.hermes:
  tags: [design, ui-ux, frontend, baize, website, geo]
  category: baize
  priority: medium
  triggers: [ui设计, 用户体验, 网站改版, 落地页, 品牌视觉, 配色, 字体]
---

# UI-UX Pro Max Skill

> 基于 [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) v2.x（22K+ stars）
> 适配为白泽造物的前端设计智能体

---

## 基本信息

| 项目 | 内容 |
|:----|:-----|
| **本源** | 开源 AI Skill，为 AI 助手（Claude Code/Cursor/Windsurf/Trae等）注入设计智能 |
| **核心能力** | 根据产品类型自动生成完整设计系统（配色/字体/风格/效果） |
| **CLI工具** | `uipro-cli`（npm包） |
| **设计系统命令** | `python3 scripts/search.py "产品关键词" --design-system -p "项目名"` |
| **官网** | [uupm.cc](https://uupm.cc) / [ui-ux-pro-max-skill.com](https://ui-ux-pro-max-skill.com) |
| **Github** | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) |

---

## 核心资源库

### 67种UI风格（部分常用）

| 风格 | 适用场景 |
|:----|:---------|
| Minimalism & Swiss Style | 企业应用、仪表盘、文档 |
| Soft UI Evolution | 企业SaaS、专业服务 |
| Organic Biophilic | 健康/可持续/文化品牌 |
| Glassmorphism | 现代SaaS、金融面板 |
| AI-Native UI | AI产品、聊天机器人 |
| Bento Box Grid | 仪表盘、产品页、作品集 |
| 3D & Hyperrealism | 游戏、产品展示 |
| Exaggerated Minimalism | 时尚、建筑、作品集 |

### 161个产品类型 → 推理规则

每个产品类型包含：
- **推荐模式**（Landing page结构）
- **风格优先级**（匹配最合适的UI风格）
- **色彩氛围**（行业合适的调色板）
- **字体氛围**（字体个性匹配）
- **关键效果**（动效和交互）
- **反模式**（什么不该做）

### 57种字体搭配

支持 Google Fonts 直接导入，中西文字体对推荐。

### 99条UX指南

涵盖最佳实践、反模式、可访问性规则。

### 25种图表类型

仪表盘和分析面板的图表推荐。

### 15种技术栈

React/Next.js/Vue/Nuxt/Svelte/Astro/HTML+Tailwind/shadcn/ui/SwiftUI/Flutter 等。

---

## 在白泽体系中的应用

### 应用场景

| 场景 | 说明 |
|:----|:-----|
| **官网迭代** | 用设计系统生成器分析白泽官网 → 输出配色/字体/风格建议 → 大白落地 |
| **GEO落地页** | 为GEO客户生成专业级别的落地页设计规范，搭配llms.txt优化 |
| **品牌视觉** | 新品牌/产品线启动时，快速生成完整视觉体系 |
| **案例展示** | 文化IP活化案例的视觉包装和展示页面 |
| **课程/H5** | AI漫剧课程等产品的落地页设计 |

### 配合 Lovart 使用

```
     文案定稿
        │
        ▼
┌──────────────────────┐
│  ui-ux-pro-max        │  ← 大白加载此skill
│  出设计规范            │
│  (配色/字体/风格/UX)   │
└──────────────────────┘
        │
        ▼
┌──────────────────────┐
│  Lovart/星流          │  ← 你上手出设计图
│  按照规范出视觉素材    │
└──────────────────────┘
        │
        ▼
      成品上线
```

---

## 使用工作流

### 第一步：加载 skill

大白在需要做前端设计时自动加载此skill。

### 第二步：运行设计系统分析

```
步骤1: 明确产品类型（如「文化品牌网站」「GEO服务落地页」「IP活化案例展示」）
步骤2: 大白匹配行业规则（Creative Agency / Portfolio / Professional Services等）
步骤3: 输出设计系统建议 → 配色 / 字体 / 风格 / 效果 / 反模式
步骤4: 谷主确认方向
步骤5: 大白落地编码或配合Lovart出图
```

### 第三步：设计系统输出模板

```
[产品类型]: 白泽造物官网
[推荐风格]: Soft UI Evolution + Minimalism
[配色]:
  主色: #8B6914 (深金棕)
  辅色: #D4A853 (暖金)
  强调色: #C1492C (红铜)
  背景: #FBF8F3 (米白)
  文字: #2D2D2D (深灰)
[字体]:
  中文标题: Noto Serif SC
  英文标题: Cormorant Garamond
  正文: Noto Sans SC
[效果]: 柔阴影 + 平滑过渡 + 卡片hover上移
[反模式]: 避免霓虹/荧光色、避免AI紫粉色渐变
[交付清单]: 响应式断点 / 对比度 / 焦点状态 / prefers-reduced-motion
```

---

## 白泽官网实践记录

记录于 2026-05-21，首次使用此skill对白泽官网(bz.yuxiuai.cn)进行改版。

### 改版前问题
- ❌ 4.3KB极简页，纯文字无图
- ❌ 无CTA按钮和转化路径
- ❌ 系统默认字体
- ❌ 无动效
- ✅ 已有JSON-LD和llms.txt（GEO基础好）
- ✅ 品牌色（暗金）调性正确

### 改版内容
- **字体**: 引入 Noto Serif SC + Noto Sans SC
- **CTA**: 双按钮「了解服务→」「联系我们→」
- **案例区**: 3个案例卡片（IP活化/AI漫剧/GEO）
- **统计锚点**: 4个数据点
- **动效**: fadeInUp + 卡片hover上移
- **GEO专区**: 新增GEO服务板块
- **JSON-LD**: 升级为ProfessionalService类型
- **llms.txt**: 从28行扩展到49行，含标签和GEO内容
- **sitemap**: 更新日期

### 改版结果
- 页面大小 4.3KB → 16.5KB
- 17项检查全部通过
- 全站8个页面可达

---

## 注意事项

1. **设计系统生成器需要 Python 3.x** 支持（如使用本地search.py脚本）
2. **白泽官网以GEO为核心目标**，设计升级服务于AI搜索引擎可见度，不做过度视觉炫技
3. **配合llms.txt + JSON-LD + 结构化数据**一起优化，设计 + GEO双线并进
4. **文化品牌设计要克制**——不是越华丽越好，干净、有文化感、易于AI解读才是目标
5. 配色保留白泽原有暗金色调（`#b8860b`）家族，不推倒重来


---

## 失败模式与兜底树

| 失败现象 | 触发条件 | 一线修复 | 仍失败兜底 |
|:---------|:---------|:---------|:----------|
| 风格选择过多导致决策瘫痪 | 67种风格无法快速定位 | 用场景→用户→目标三步缩小到3-5个候选 | 选默认风格 |
| 设计代码生成适配问题 | 生成的CSS/HTML在当前环境不兼容 | 检查核心浏览器兼容性，降级特性 | 退回无特效的基础版本 |

## 反例黑名单

| 行为 | 为什么不行 | 替代做法 |
|:-----|:----------|:---------|
| ❌ 一次性给用户全部风格选项 | 决策成本太高 | 先按场景筛选，只给3-5个推荐 |
