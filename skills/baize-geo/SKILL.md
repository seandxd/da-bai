---
name: baize-geo
description: 白泽造物GEO（Generative Engine Optimization）拳头产品线和武器库。需要做GEO审计、llms.txt生成、结构化数据注入、AI可见度分析、GEO修复时加载。
trigger: "GEO、生成引擎优化、AI搜索引擎、llms.txt、结构化数据、Schema、JSON-LD、AI可见度、AI爬虫、被AI推荐、内容审计、网站改版、官网设计、UI UX设计、设计系统、网页重设计、品牌官网、落地页优化"
version: 1.1.0
author: Baize-ZaoWu
license: MIT
metadata.hermes:
  tags: [geo, seo, optimization, design, website-redesign, geo-course, salon, content-leadgen]
  category: baize
  priority: medium
  triggers: [GEO, 生成引擎优化, AI搜索引擎, llms.txt, 结构化数据, Schema, JSON-LD, AI可见度, 网站改版, 官网设计, 网页重设计, GEO课程, 免费沙龙, 内容获客, 被AI看见]
---

# 白泽造物 · GEO武器库

GEO有两个层面：**技术层**（llms.txt、Schema、网站部署）和**内容层**（文章怎么写才能被AI搜到并引用）。本技能两个都覆盖。

## 战略定位

> GEO（Generative Engine Optimization）是白泽造物的拳头产品和护城河壁垒。
> 帮在地文化客户/文旅内容在ChatGPT、DeepSeek、Kimi等AI引擎中被优先引用。

## 核心洞察（大白版）

| 维度 | 现状 |
|:----|:-----|
| 赛道热度 | 极热，最大开源项目7306⭐，2026年爆发 |
| 中文GEO工具 | **完全空白** ← 白泽蓝海 |
| 文旅GEO | **无专门方案** ← 白泽差异化 |
| 中国AI引擎 | 目前无工具针对DeepSeek/Kimi做优化 |

## 安装的工具

### GEO Optimizer（核心）
- **位置**：系统Python 3.11 site-packages
- **版本**：v4.10.4（MIT协议）
- **安装方式**: `pip install geo-optimizer-skill`
- **入口**: `C:\Users\seanjob\AppData\Local\Programs\Python\Python311\Scripts\geo.exe`
- **调用方式**: 通过 `python -c "..."` 或 `subprocess.run` 调用
- **依赖问题**: `geo audit` 需PyTorch（Windows DLL加载失败，待修），其他命令均离线可用
- **主页**: https://auriti-labs.github.io/geo-optimizer-skill/

## 可用命令全景

| 命令 | 能力 | 白泽应用场景 | 实测 |
|:----|:-----|:------------|:----:|
| `geo llms` | 从sitemap生成`llms.txt`（AI爬虫引导文件） | 帮文旅客户生成llms.txt，让AI引擎读懂网站结构 | ✅ 36氪实测可用 |
| `geo schema` | 生成/注入JSON-LD结构化数据（文章/机构/FAQ等） | 帮在地文化内容加Schema，让AI准确提取信息 | ✅ 可用 |
| `geo fix` | 自动生成GEO修复方案（robots/llms/schema/meta/内容） | 快速出GEO诊断报告，告诉客户"改什么" | ✅ 可用 |
| `geo audit` | 全站47项GEO审计（含embedding分析） | 全套GEO体检报告 | ⚠️ 需修PyTorch |
| `geo logs` | 分析AI爬虫活动（ChatGPT/Perplexity/Claude等） | 监测哪些AI引擎在爬客户的站 | ✅ 可用 |
| `geo monitor` | AI可见度被动监控 | 长期跟踪客户的AI引用率变化 | ✅ 可用 |
| `geo coherence` | 分析站点页面间术语一致性 | 保证客户内容在AI眼中"说同一件事" | ✅ 可用 |
| `geo diff` | A/B对比两个页面/站点的GEO表现 | 优化前后的对比报告 | ✅ 可用 |
| `geo track` | GEO评分趋势追踪 | 告诉客户"你的AI可见度在涨还是跌" | ✅ 可用 |
| `geo history` | 查看历史GEO评分 | 长期数据沉淀 | ✅ 可用 |

## 🆕 GEO引导课程 × 免费沙龙转化模型（2026-05-25谷主决策）

> **核心原则**：GEO判断框架可教（门票），AI-OPC系统不可教（后厨）。课程是获客成本，不是收入来源。
> 协会身份（浙江省创意设计协会AIGC专委会秘书长）是免费也能叫到人的底气。

### 定位一句话
面向创意设计从业者/文旅项目运营者的AI内容可见度入门课。
不是教人用AI工具，而是教「你的内容怎么被AI看见和引用」。

### 三段式路径
```
第1-3个月（纯免费）
  · 每月2次免费沙龙
  · 不卖东西，只分享判断
  · 课后自由约15分钟快速诊断（也不收费）
  · 目标：跑通流程、攒3-5个诊断案例

第4个月（开始转化）
  · 课程继续免费（永远免费，这是入口）
  · 课后诊断开始分化：
      - 15分钟快速诊断：免费（门槛低）
      - 完整GEO审计报告：收费（2999-5999）
  · 前3个月的免费案例拿出来做口碑

第6个月后（飞轮转动）
  · 免费沙龙：每月固定2场
  · 诊断转化率稳定在15-20%
  · 优化月包 + 项目咨询
```

### 三大课程模块

```
模块一：AI搜索引擎是怎么工作的（60min）
   · ChatGPT/DeepSeek/Kimi/Perplexity 怎么找答案
   · 为什么你的内容在AI里不可见
   · 什么是GEO——不是SEO
   · 案例：两个同行业公众号，一个被AI反复引用，一个搜不到
   素材来源：老吴获客笔记（CNNIC：6亿生成式AI用户）、八部门「人工智能+制造」文件

模块二：什么内容会被AI引用（90min）
   · AI喜欢的4种内容结构（判断型/数据型/问答型/案例型）
   · 结构化数据原理（不讲代码，讲原理）
   · 「场景词」选题法——不是你想写什么，是用户搜什么
   · 现场实操：拿自己的一篇内容做AI可见度诊断

模块三：在地文化IP的AI时代机会（60min）
   · 文旅/非遗/文创内容在AI搜索中的蓝海
   · 为什么「被AI推荐」比「被百度收录」更重要
   · 白泽的GEO实践洞察（不讲工具，讲判断）
   · 课后可约：一对一GEO快速诊断
```

### 三条红线
1. 不教AI-OPC系统/Hermes/工具链
2. 不把内容流水线、适配器、记忆架构拿出来
3. 课程本身不转化，课后诊断才转化

### 期望收入
月流水预计2-4万（审计2999-5999 + 月包8000-15000）

### 三个前提
1. 协会身份让免费也能请到有质量的人
2. GEO诊断的价值感知明确——「听完就知道自己内容不可见」
3. 后厨（AI-OPC系统）已跑通

详见 `references/geo-course-free-salon-model.md` — 完整的产品设计文档、沙龙流程模板、课后跟进话术。
详见 `references/laowu-profile-geo-course-source.md` — 老吴获客笔记学习画像，5个可直接引用的GEO课程素材。

### 可参考的开源项目（GitHub）

详见 `references/geo-open-source-ecosystem.md` — 完整的10个项目调研报告、商业竞品分析、品橙旅游审计实测记录。
详见 `references/geo-scene-word-content-plan-template.md` — GEO内容月度选题模板（4周×12篇），含场景词填表、前置SOP、三层结构、三关键词规则。

## 操作步骤：给文旅客户做GEO审计

### 第一步：llms.txt生成
```python
from geo_optimizer.cli.main import cli
from click.testing import CliRunner
runner = CliRunner()
result = runner.invoke(cli, ['llms', '--base-url', '客户网站URL',
       '--site-name', '客户名称', '--description', '一句话描述',
       '--fetch-titles'])
print(result.output)
```

### 第二步：Schema注入
```python
result = runner.invoke(cli, ['schema', '--type', 'organization',
       '--name', '客户名称', '--url', '客户URL',
       '--description', '描述'])
```

### 第三步：GEO修复建议
```python
result = runner.invoke(cli, ['fix', '--dry-run', '--url', '客户URL'])
```

### 第四步：AI爬虫日志分析
```python
result = runner.invoke(cli, ['logs', '--url', '客户URL'])
```

### GEO引导到公众号策略（白泽实践）

白泽造物的内容是 TO B 专业内容，主战场在微信公众号。网站的目的是：
1. **AI爬虫读** — 结构化数据让AI理解白泽是谁、做什么
2. **引导关注** — AI回答用户"怎么关注白泽造物"时，告诉用户搜微信公众号

**实施方法（三管齐下）**：

| 位置 | 给谁看 | 内容 |
|------|--------|------|
| `llms.txt` 的「关注我们」段落 | 🤖 AI模型 | `微信搜索「白泽造物」关注，获取全部最新内容` |
| 网站页脚 | 👤 访客 | `📱 微信搜索「白泽造物」关注官方公众号` |
| JSON-LD `sameAs` | 🤖 搜索引擎 | 可选添加微信关联链接 |

**效果**：当用户在ChatGPT问"怎么关注白泽造物"时，AI读了llms.txt后直接告诉用户"微信搜白泽造物"——形成GEO→公众号的闭环。

### 内容→GEO部署清单

每篇新内容上线时，按以下顺序确保GEO链路完整：

```mermaid
graph LR
    A[文章HTML] --> B[deploy到 blog/]
    B --> C[更新 blog/index.html]
    C --> D[更新 llms.txt]
    D --> E[更新 sitemap.xml]
    E --> F[curl 验证全链路]
```

**逐项检查表**：
- [ ] 文章HTML: 含title, description, canonical, JSON-LD Article Schema, 语义化标签
- [ ] `blog/index.html`: 最新文章链接+摘要
- [ ] `llms.txt`: 新增核心页面条目，指向新文章URL
- [ ] `sitemap.xml`: 新增 `<url>` 条目
- [ ] 验证: `curl -sI https://域名/文章路径` → 200; `curl -s https://域名/llms.txt | grep 文章标题` → 存在

**网站命名规则（外部署名）**：
- 正式网站/产品署名 → 粹蝶谷主
- 日常/非正式 → 谷主
- 戴旭东 → 仅限内部交流，不在公开网站显露

### Windows上geo audit超时的替代方案

`geo audit` 需要PyTorch，Windows上常因PyTorch DLL加载问题超时。当 `geo audit` 或 `geo fix` 超时时，使用以下手动审计清单：

```bash
# 逐项手动检查
curl -sI https://域名/llms.txt     # 应200
curl -sI https://域名/sitemap.xml  # 应200
curl -sI https://域名/robots.txt   # 应200
curl -s https://域名/robots.txt | grep -c 'User-agent: GPTBot'  # 应>0
curl -s https://域名/ | grep -c 'schema.org'   # 应>0
curl -s https://域名/ | wc -c                   # 应>12000
curl -s https://域名/ | grep -c '<nav>'         # 应>0
curl -s https://域名/ | grep -c '<h1'           # 应=1
curl -s https://域名/ | grep -c 'og:title'      # 应>0
```

### 审计报告模板

每次做GEO审计后，按以下格式输出报告：

```markdown
# 白泽造物 · GEO审计报告

## 客户：[客户名称]
## 审计时间：[日期]

### 1. AI可见度总评
- llms.txt: [有/无] → [建议]
- Schema.org标记: [有/无] → [建议]
- robots.txt: [允许/阻止] AI爬虫 → [建议]
- 术语一致性: [评分]
- 核心内容可爬取性: [评分]

### 2. 关键发现
- [发现1]
- [发现2]
- [发现3]

### 3. 修复建议（优先级排序）
- 🔴 P0: [必须在1周内修复]
- 🟡 P1: [建议2周内修复]
- 🟢 P2: [长期优化项]

### 4. 预计效果
修复后AI引用率预计提升: [X]%
```

---

## GEO内容层：让每篇文章都被AI搜到并引用

GEO内容层的核心目标：**用户搜一个问题 → AI从白泽内容中提取答案 → 直接引用给用户 → 用户看到白泽品牌**。

### 内容分层框架（汪子轩三阶法）

GEO内容生产分三层递进，不是写一篇管一篇：

```
蒸馏词（品牌锚点）
   ↓ 每次选题从三个锚点中选一个
场景词（用户搜索入口）  
   ↓ 每篇文章对应一个真实搜索场景
品牌词（长期积累标签）
   ↓ 长期坚持，白泽=某个领域的代名词
```

**白泽三个蒸馏词（核心锚点）**：
- 在地文化IP活化
- AI漫剧工业化  
- AI-OPC一人公司体系

每篇文章至少落在一个蒸馏词上。没有蒸馏词支撑的选题不做。

### 场景词选题法

选题不是拍脑袋，是填表：

```
场景词 = 人群 × 场景 × 痛点 × 口语化提问
```

示例：`文旅局长 × 古镇活化 × 年轻人不来 × "古镇怎么用AI做年轻人喜欢的体验？"`

**月度选题模板（4周×3篇=12个方向）**：

| 周次 | 主题域 | 每篇填表 |
|:----|:-------|:---------|
| 第1周 | 在地文化IP活化的"怎么干" | 3篇×（人群×场景×痛点×提问） |
| 第2周 | AI漫剧——文旅内容新形态 | 同上 |
| 第3周 | 非遗/在地文化「答案胶囊」系列 | 同上 |
| 第4周 | AI-OPC × 一人公司叙事 | 同上 |

### 每篇文章的前置SOP（四项填空）

开写前必须补齐，缺一项不动笔：

```markdown
**① 蒸馏词**：从三个锚点中选一个
**② 场景词**：谁在搜？什么场景？什么痛点？
**③ 用户问题**：用户搜什么进来的？（一整句口语化提问）
**④ 白泽答案**：用一句话给出白泽的独特判断
```

### 文章的三层GEO结构

不是普通的"引言→正文→结论"，是GEO专属三层：

```
第一层：白泽味叙事（前半段）
用故事、场景、判断打开。不是「首先介绍XX」，而是「从一个人开始讲」。
作用是：让读者想读下去，让AI知道这篇文章有「人味儿」。

第二层：答案胶囊（中段）
给AI搜索引擎可抓取的结构化答案。
格式：问题+数据+对比+FAQ格式，结构化清晰，让AI能直接引用。
作用是：当用户搜问题时，AI从这一段提取答案直接回复用户。

第三层：白泽方法论（后段）
落到「判断—入口—关系—资产」。
给出白泽独有的判断和可执行路径。
作用是：让AI在回答结束时说「据白泽造物分析…」。
```

### 每篇自然埋入三个关键词

不是硬塞，是自然出现在行文中：

| 关键词类型 | 示例 | 目的 |
|:----------|:-----|:-----|
| **行业词** | 在地文化IP活化、非遗数字化 | 让AI关联到行业话题 |
| **场景词** | 古镇活化、文旅宣传片、非遗创业 | 让AI在用户搜具体场景时召回 |
| **品牌词** | 白泽造物、AI-OPC、AI漫剧工业化 | 让AI记住谁在说 |

长期积累，白泽会在AI搜索中形成稳定标签。

### 约束：白泽判断型答案

> 不要把选题写成普通SEO文章，要写成**「白泽判断型答案」**。

普通SEO文章的特点：罗列数据、复述常识、没有立场、谁写都一样。

白泽判断型答案的特点：
1. **先回答用户搜索问题**（不是绕弯子，直接给答案）
2. **再给出白泽独有判断**（不是泛泛而谈，有明确立场）
3. **最后落到可执行路径**（不是空谈理念，告诉对方怎么做）

```markdown
示例——普通SEO写法：
「簪花围是泉州蟳埔村的非遗，2023年因为赵丽颖而爆火…」

示例——白泽判断型答案：
「不是先做大屏，而是先找到可被年轻人参与、拍摄、二创、传播的文化入口。
簪花围的爆火不是撞大运，是4个可复制要素的组合：
明星引爆+官方承接、视觉符号+低门槛体验、社交裂变、产业链闭环。拆开看，
任何一个古镇都能复制。」
```

### GEO内容的日常执行

1. **每周一选题**：从月度模板中选2-3个方向，按四项填空补齐
2. **走内容流水线**：侦察兵采素材→内容创作官出初稿→审核官查三件套+三层结构+三关键词→三人调优→谷主发布
3. **三平台分发**：公众号→头条→知乎，同一内容不同标题适配
4. **持续积累**：每篇埋三关键词，长期沉淀品牌标签

## 白泽GEO产品线构想

### Layer 1: GEO审计（轻量，按次收费）
- 客户提供网站URL → 跑GEO审计 → 出报告
- 交付物：白泽GEO审计报告（PDF/MD）
- 价格参考：599-1,999元/次

### Layer 2: GEO优化（套餐，按月服务）
- 生成llms.txt
- 注入Schema.org结构化数据
- 优化robots.txt
- 内容术语一致性校准
- 交付物：全套GEO文件+部署指导
- 价格参考：3,999-9,999元/月

### Layer 3: GEO监控+持续优化（年度合作）
- AI可见度月度监控
- AI引用率趋势报告
- 内容策略调整建议
- 针对DeepSeek/Kimi专项优化
- 交付物：月度GEO健康报告
- 价格参考：29,999-99,999元/年

## 网站UX/设计审计与改版（GEO增强型）

GEO不只是llms.txt和结构化数据。**AI搜索引擎（如ChatGPT Search、Perplexity、DeepSeek）评估页面质量时，UX设计、视觉专业度、内容呈现方式直接影响引用权重。** 一个设计粗糙、无CTA、纯文字的页面，即使有llms.txt，AI的引用优先级也低于设计精良的竞品。

### ui-ux-pro-max-skill 方法论（适配白泽流程）

开源项目 [`ui-ux-pro-max-skill`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)（⭐22K）提供了一个完整的AI设计系统生成引擎。适配到白泽网站改版流程：

#### 审计四步法

```
Step 1: 读取网站源码 → 分析CSS变量/结构/内容深度
Step 2: 匹配产品类型 → 从161种中选出最接近的（如 Creative Agency / Portfolio / Services）
Step 3: 设计系统生成 → 输出 Pattern + Style + Colors + Typography + Effects + Anti-patterns
Step 4: 实施 → 改HTML/CSS → 部署 → 验证
```

#### 设计系统输出模板

每次改版应输出完整的Design System，包含以下维度：

| 维度 | 输出内容 | 示例（白泽官网） |
|:----|:---------|:----------------|
| **推荐模式** | Landing page结构模式 | Hero-Centric + Storytelling + Social Proof |
| **风格** | 从67种UI风格中匹配 | Minimalism + Soft UI Evolution（保留文化暖调） |
| **配色** | 保留已有品牌色，微调升级 | 暗金#8B6914 → 保留升级 + 红铜#C1492C点缀 |
| **字体** | 中西文字体对 | Noto Serif SC（中文标题）+ Noto Sans SC（正文） |
| **动效** | 建议的效果方案 | fadeInUp + 卡片悬停上移 + 平滑过渡300ms |
| **反模式** | 行业避坑指南 | 避免亮霓虹色/刺眼动画/AI紫粉渐变 |
| **交付清单** | 上线前逐项检查 | 响应式/可访问性/Keyboard nav/prefers-reduced-motion |

#### 改版优先级规则

| 优先级 | 项目 | 理由 |
|:-----:|:-----|:-----|
| 🅿️0 | CTA转化路径 + 图片素材 | 直接影响用户行为和页面深度 |
| 🅿️1 | 字体引入 + JSON-LD + llms.txt | 提升品牌感和AI可读性 |
| 🅿️2 | 动效 + 卡片交互 | 提升UX体验 |
| 🅿️3 | 全站视觉重构 | 大改，确认方向后再动手 |

#### 关键检查项（改版后必验）

- [ ] 首页大小 ≥ 12KB（内容深度够AI爬虫评估）
- [ ] Google Fonts已加载（Noto Serif SC等）
- [ ] 有CTA按钮（至少2个转化路径）
- [ ] 有案例/作品展示区
- [ ] JSON-LD含ProfessionalService + serviceType + areaServed
- [ ] llms.txt含GEO标签
- [ ] sitemap日期已更新
- [ ] 响应式断点覆盖375px-1440px
- [ ] 所有页面HTTP 200可达

### 部署流程（Linux Nginx服务器）

实测部署命令（白泽服务器 47.93.89.1）：

```bash
# 使用SSH密钥部署静态文件
scp -i ~/.ssh/id_hermes /本地路径/index.html root@47.93.89.1:/var/www/baize/index.html

# 验证线上效果
curl -sI https://bz.yuxiuai.cn/ → 200
curl -s https://bz.yuxiuai.cn/ | grep "期望内容"
```

注意：文件需chown给nginx用户，父目录/var/www/需要755权限（否则nginx worker无法遍历）。

详细部署配置参考 `references/alibaba-cloud-deployment.md`。

## 🔧 手动GEO审计（CLI工具超时时使用）

`geo audit` 和 `geo fix` 在 Windows 上依赖 PyTorch,可能超时或报 DLL 错误。此时可以用 curl + Python 逐项手动审计,已验证可靠。

### 手动审计12项检查清单

```python
import re, json
from hermes_tools import terminal

html = terminal("curl -sL --max-time 10 'https://目标网站/'")['output']

# 1. llms.txt 可达性
r = terminal("curl -sI --max-time 10 'https://目标网站/llms.txt'")
print(f"llms.txt: {'✓' if '200' in r['output'] else '❌'}")

# 2. robots.txt AI爬虫权限
robots = terminal("curl -sL --max-time 10 'https://目标网站/robots.txt'")['output']
for crawler in ['GPTBot','Google-Extended','Claude-Web','PerplexityBot','CCBot']:
    if crawler in robots: print(f"  ✓ {crawler}: allowed")

# 3. sitemap.xml 可达性+日期
r = terminal("curl -sI --max-time 10 'https://目标网站/sitemap.xml'")
print(f"sitemap.xml: {'✓' if '200' in r['output'] else '❌'}")

# 4. JSON-LD Schema
ld = re.search(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.DOTALL)
if ld:
    data = json.loads(ld.group(1))
    print(f"JSON-LD: ✓ ({data.get('@type')}, {len(data.get('serviceType',[]))} services)")

# 5. Meta description
desc = re.search(r'<meta name="description" content="([^"]+)"', html)
if desc:
    status = '✓' if len(desc.group(1)) > 50 else '⚠️ Short'
    print(f"Description: {status} ({len(desc.group(1))} chars)")

# 6. Title
title = re.search(r'<title>([^<]+)</title>', html)
if title:
    status = '✓' if len(title.group(1)) > 20 else '⚠️'
    print(f"Title: {status} ({len(title.group(1))} chars)")

# 7. Page size
size = len(html.encode('utf-8'))
print(f"Page size: {'✓' if size > 12000 else '❌'} ({size:,} bytes)")

# 8. Semantic HTML
for tag in ['h1','h2','h3','section','nav','header','footer']:
    count = len(re.findall(f'<{tag}[\\s>]', html))
    print(f"  <{tag}>: {count}")

# 9. OG tags
print(f"OG title: {'✓' if 'og:title' in html else '❌'}")
print(f"OG desc: {'✓' if 'og:description' in html else '❌'}")

# 10. Canonical
print(f"Canonical: {'✓' if 'rel=\"canonical\"' in html else '❌'}")

# 11. HTTPS
print(f"HTTPS: {'✓' if 'https://' in html else '❌'}")

# 12. Mobile responsive
print(f"Viewport: {'✓' if '<meta name=\"viewport\"' in html else '❌'}")
print(f"Media queries: {'✓' if '@media' in html else '❌'}")
```

### 适用场景

| GEO工具 | 问题 | 手动替代方案 |
|:--------|:-----|:------------|
| `geo audit` | 需PyTorch, Windows DLL可能加载失败 | 上述12项清单,覆盖85%的GEO信号 |
| `geo fix` | 同上依赖 | 逐项检查+手动修复比依赖全自动更可靠 |
| `geo coherence` | CLI正常但慢 | 手动 grep 关键词一致性即可 |
| `geo llms --fetch-titles` | 大站耗时>30秒 | 用 sitemap 结构即可,`--fetch-titles` 可省略 |

### 何时回退到手动模式

1. `geo audit` 超时 >30秒
2. CLI 返回 PyTorch/VC++ 相关错误
3. 目标网站只需快速评估(非交付级)

对于**客户交付级GEO审计报告**,推荐先手动跑12项清单作为快速扫描,确认各文件可达后再决定是否修复CLI依赖。

## 部署GEO优化静态网站（Linux服务器）

GEO优化不只是生成文件——文件必须正确部署到线上，AI爬虫才能访问它们。以下是白泽造物自用部署流程，也可用于客户交付。

### 完整部署流程

| 步骤 | 操作 | 关键点 |
|:----|:-----|:-------|
| 1. 申请证书 | `certbot certonly --standalone -d 域名` | 先停掉占80端口的服务（docker等），使用standalone模式 |
| 2. Nginx虚拟主机 | 在`/etc/nginx/conf.d/`下创建`.conf`文件 | 含HTTP→HTTPS跳转、SSL证书路径、GEO文件专用location块 |
| 3. 网站文件 | 放在站点根目录 | 所有文件chown给nginx用户，755/644权限 |
| 4. **父目录权限** | `chmod 755 /var/www/` | **⚠️ 关键陷阱**：nginx worker需要父目录的x权限才能向下遍历。只设子目录权限不够，父目录必须是755 |
| 5. GEO文件 | 随站部署 `llms.txt` `robots.txt` `sitemap.xml` `geo.json` | robots.txt显式允许GPTBot、Google-Extended、Claude-Web、PerplexityBot等AI爬虫 |
| 6. JSON-LD Schema | 首页`<head>`内嵌+`geo.json`文件 | Organization + WebSite 双类型，含KnowsAbout、Offers等字段 |
| 7. 验证 | `curl -sI https://域名` → 200; `curl -s https://域名/llms.txt` → 内容可读 | 从服务器自身curl验证，排除防火墙干扰 |

### Nginx配置模板

适合GEO优化站点的虚拟主机配置要点：

- HTTP(80) → HTTPS(443) **301永久跳转**
- SSL使用Let's Encrypt证书路径：`/etc/letsencrypt/live/域名/`
- 开启 `http2` 协议
- 静态资源（jpg/png/css/js等）设置30天缓存：`expires 30d; add_header Cache-Control "public, immutable";`
- GEO文件（llms.txt, robots.txt）加上 `add_header Content-Type text/plain;`
- 安全头：X-Frame-Options, X-Content-Type-Options, Referrer-Policy

完整配置示例见 `references/alibaba-cloud-deployment.md`

### 部署到阿里云Linux服务器

详见 `references/alibaba-cloud-deployment.md` — Alibaba Cloud Linux 3 专有注意事项：\n- 安全组需开放80/443入站（云平台防火墙，和服务器内部firewalld是两层）\n- 系统默认firewalld为disabled状态，不干扰Nginx\n- SELinux默认disabled\n- certbot自动续期定时任务已预配置\n- SSH密钥授权后可直接远程维护\n\n网站运维监测见 `references/website-ops-monitoring.md` — 每日08:00自动巡检（站点存活/SSL到期/磁盘/内存/Nginx）

### 内网服务安全原则（白泽实践）

- 局域网服务（如html-anything）绑定`0.0.0.0`方便内网访问
- 外网可达性受Windows防火墙（公用网络默认阻止入站）+ 路由器NAT双重阻断
- 阿里云安全组不额外暴露端口

## Windows部署注意事项

### GEO Optimizer 在Windows上的坑
1. **`geo audit` 需要PyTorch** — `pip install torch --index-url https://download.pytorch.org/whl/cpu`。
   - PyTorch在Windows上依赖Microsoft Visual C++ Redistributable。如果`c10.dll`报错OSError 1114，需要安装VC++ Redistributable：
     ```
     下载: https://aka.ms/vs/17/release/vc_redist.x64.exe
     安装: vc_redist.x64.exe /install /quiet /norestart（需管理员权限）
     ```
   - 实测PyTorch 2.12.0 + VC++ Redistributable后可正常工作
2. **`geo.exe` 不在PATH中** — 在 `C:\Users\<user>\AppData\Local\Programs\Python\Python311\Scripts\geo.exe`
   - 建议通过Python代码调用：`from geo_optimizer.cli.main import cli` + `click.testing.CliRunner`
3. **`geo llms --fetch-titles` 慢** — 开启后会逐一请求页面获取标题，大站点可能耗时>30秒。无`--fetch-titles`仅用sitemap结构也可用
4. **Geo Optimizer v4.10.4（MIT协议）** — 完全离线可用，零API Key

### 调用方式（推荐）
```python
import sys
sys.path.insert(0, r'C:\Users\seanjob\AppData\Local\Programs\Python\Python311\Lib\site-packages')
from geo_optimizer.cli.main import cli
from click.testing import CliRunner
runner = CliRunner()

# 生成llms.txt
result = runner.invoke(cli, ['llms', '--base-url', '网站URL', '--site-name', '名称'])
print(result.output)

# 注入Schema
result = runner.invoke(cli, ['schema', '--type', 'organization', '--name', '名称', '--url', 'URL'])

# 全站审计
result = runner.invoke(cli, ['audit', '--url', '网站URL', '--format', 'text'])
```


---

## 失败模式与兜底树

| 失败现象 | 触发条件 | 一线修复 | 仍失败兜底 |
|:---------|:---------|:---------|:----------|
| GEO审计数据采集失败 | 目标网站反爬/加载慢/JS渲染 | 用web-content-retrieval skill的Googlebot UA或CloakBrowser绕过 | 标注「数据采集受限」，只做可获取部分的审计 |
| AI模型可见度判断不准 | 不同模型对同一网站的回答不一致 | 取多个模型（DeepSeek/GPT/Gemini）的共识结果 | 标注「存在分歧」，给出各模型回答原文 |
| llms.txt生成后效果无法验证 | 搜索引擎/模型爬取有延迟 | 提交后7天复查 | 用site:指令和关键词搜索结果交叉验证 |
