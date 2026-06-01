---
name: presentation-generator
description: 用户要求做PPT、沙龙演示、课程材料、方案展示时加载。把Markdown内容渲染成交互式HTML网页PPT，支持翻页导航、演讲备注、手机自适应、图片嵌入，双击HTML即可打开。
trigger: 触发词：PPT、演示、沙龙、路演、交互式PPT、网页PPT、提案PPT、render presentation
version: 1.0.0
author: Baize-ZaoWu
license: MIT
metadata.hermes:
  tags: [presentation, ppt, tool]
  category: baize
  priority: low
  triggers: [触发词：PPT, 演示, 沙龙, 路演, 交互式PPT, 网页PPT, 提案PPT, render presentation]
---

# 交互式网页PPT生成器

## 核心原理

用Python脚本把内容模板 + 数据 → 渲染成单个自包含HTML文件。HTML内嵌全部CSS + 交互JS，双击即可在浏览器打开，不依赖任何PPT软件。

## 触发条件

当用户说以下内容时，**必须加载本skill**：
- "帮我做个PPT"、"需要一份演示"、"沙龙PPT"
- "方案能不能做成展示的"
- "把内容渲染成网页版"
- "客户想看的效果"
- "手机能看的PPT"

## 工作流程

### 第1步：确定内容

用户提供的内容有三种来源：
1. **已有PPT文档**（docx/pdf）→ 读取并提取所有页内容
2. **提案引擎输出**（Markdown报告）→ 解析章节为幻灯片
3. **口述需求** → 追问结构（封面→正文几页→结尾）

**如果用户给了PPT文档**：完整读取后按页整理内容+演讲词备注

### 第2步：构建幻灯片数据

每张幻灯片是一个类似dict的结构：
```python
slides = [
    {
        "title": "封面标题",
        "content": "正文内容（支持Markdown格式）",
        "notes": "演讲备注（演讲者才看得到）",
        "images": []  # 可选配图
    },
    # ...
]
```

### 第3步：选择配色风格

| 风格 | 色值 | 适合场景 |
|------|------|---------|
| 深色渐变（默认） | #0a0a1a → #1a1a2e | 科技/文化/创意路演 |
| 白底简洁 | white背景+深色文字 | 正式商务汇报 |
| 暖色调 | #2d1810 → #4a2c1a | 非遗/传统文化主题 |
| 绿色系 | #0d2818 → #1a3a2a | 生态/乡村/在地文化 |
| 紫色系（遗产） | #0f0c29 → #302b63 → #24243e | 文化IP提案/创意路演 |
| 琥珀色（遗产） | #1c1917 → #292524 | 非遗/传统文化主题增强版 |
| 翠绿色（遗产） | #022c22 → #064e3b | 生态/在地文化深色版 |
| 石板蓝（遗产） | #0f172a → #1e293b | 高端商务汇报 |

### 第4步：生成HTML

Python脚本（详见`templates/render-presentation.py`）输出单个HTML文件。可直接发给用户。

### 第5步：交付

- 存到用户指定位置（默认 `/opt/data/baize-ip-demo/`）
- 通过飞书MEDIA发送文件
- 告知用户：**双击HTML文件，浏览器直接打开，无需任何软件**

## 文件位置

- HTML输出：`/opt/data/xxx/xxx-presentation.html`（用户指定的项目目录下）
- Python渲染脚本：`templates/render-presentation.py`
- 示例模板参考：`references/salon-presentation-example.md`

## 示例（已完成的）

### 1. 白泽造物·IP商业化提案演示
- 页数：4页（封面→分析→产品→路径）
- 风格：深色渐变
- 位置：`/opt/data/baize-ip-demo/demo-presentation.html`
- 特点：提案引擎输出→自动渲染

### 2. 5月14日沙龙PPT
- 页数：23页（完整还原26页PPT内容+6个案例）
- 风格：深色渐变，分节配色（紫/琥珀/翠绿/紫色）
- 位置：`/opt/data/baize-kb/wiki/沙龙/salon-presentation.html`
- 特点：含演讲备注模式

## 交互功能

- ◀ ▶ 按钮翻页或键盘左右键
- 手机左右滑动翻页
- 点击「📝 演讲备注」显示/隐藏该页演讲词
- 手机自动适配（响应式布局）
- 可下载保存为离线HTML文件

## 常见陷阱 ⚠️

1. **图片路径问题**：HTML中的图片需用base64嵌入或网络绝对URL，不要用本地路径
2. **内容不要超长**：每页正文控制在300字以内，否则手机显示需要滚动
3. **备注保持简洁**：每页备注不超过80字，演讲者一眼能读完
4. **不要在页内放视频**：HTML文件会超大，建议用链接跳转
5. **文件名无空格和中文**：防止Windows路径问题
6. **外部案例数据务必核实**：从二手来源（公众号/个人号文章）获取的案例数据（创始人名、成立年份、门店数等）经常失真。在嵌入PPT前必须执行外部案例来源验证协议（见 content-automation-pipeline 的 references/external-case-verification-protocol.md）。2026-05-15 教训：沙龙PPT引用D&DEPARTMENT时写「47个都道府县各设一个据点」，实际是17个县，47是目标。一篇PPT里有一个核心事实站不住脚，整份公信力归零。

## ⚠️ CSS模板格式陷阱（重要）

`render-presentation.py` 中的CSS模板字符串同时包含Python `str.format()` 占位符（`{bg_start}`等）和CSS花括号（`{ margin: 0 }`等）。Python的 `str.format()` 会尝试解析所有花括号，导致 `KeyError: ' margin'` 错误。

**修复方法一（推荐——用 .replace() 绕开 str.format()）**
定义CSS时使用标记占位符（BGS, BGE, TXT, ACC, MUT），渲染时用 `.replace()` 注入颜色值。**不需碰CSS模板中的花括号，最可靠：**

```python
CSS = \"\"\"* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: ...; }
.slide { background: linear-gradient(135deg, BGS, BGE); color: TXT; }
.slide strong { color: ACC; }
.slide em { color: MUT; }
.data-card .big-num { color: ACC; }
\"\"\"
# 注入颜色值
t = THEMES["deep"]
css = CSS.replace("BGS", t["bg_start"]).replace("BGE", t["bg_end"])
css = css.replace("TXT", t["text"]).replace("ACC", t["accent"])
css = css.replace("ACC2", t["accent2"]).replace("MUT", t["muted"])
```

**修复方法二：CSS花括号加倍**
CSS中的花括号必须加倍——{ 写成 {{，} 写成 }}。格式占位符保持单花括号。
```python
STYLES = \"\"\"
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
.slide {{ background: linear-gradient(135deg, {bg_start}, {bg_end}); }}
\"\"\"
```

**如果运行时报 `KeyError: ' margin'` 或类似错误**——CSS花括号被 str.format() 误解析了，立即改用方法一（.replace）。**简单判断：跑一遍，报错就切方法一。**

## 🔴 Red Flags

| 危险信号 | 正确做法 |
|---------|---------|
| 不超过30页 | 拆分或精简，最好控制在20页以内 |
| 每页正文超过300字 | 拆成多页或精简内容 |
| 包含嵌入表格 | 用列表或图示替代复杂表格 |
| 需要实时数据/API | 这是一个"静态快照"，不是实时应用 |
| CSS模板渲染失败（KeyError） | CSS花括号未加倍，用.replace()绕开或全文搜索修复 |


---

## 失败模式与兜底树

| 失败现象 | 触发条件 | 一线修复 | 仍失败兜底 |
|:---------|:---------|:---------|:----------|
| HTML PPT渲染格式错乱 | Markdown转HTML时结构解析错误 | 检查Markdown层级，修复缩进和空格 | 回退到纯Markdown文字版本 |
| 手机端自适应失效 | 屏幕<768px时内容溢出或字体过小 | 用`<meta viewport>` + CSS media queries修复 | 降级为固定宽度的PDF版本 |

## 反例黑名单

| 行为 | 为什么不行 | 替代做法 |
|:-----|:----------|:---------|
| ❌ 不加meta viewport直接交付 | 手机端显示灾难 | 交付前必须在手机预览 |
