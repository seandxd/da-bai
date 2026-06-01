# Skill 编写指南（Matt Pocock 风格）

> 来源：mattpocock/skills（10.2万⭐, MIT）研读提炼
> 更新时间：2026-05-24

## 核心原则

### 1. 短小
**最长的skill 117行，最短的7行。** 超长的skill会被AI跳过部分内容。

拆分规则：
- SKILL.md 超过100行 → 拆分到 references/ 或 scripts/
- 每个skills只做一件事（单一职责）

### 2. description 是AI选skill的唯一依据
description字段在系统prompt中和所有已安装skill并列展示。AI靠它决定调哪个。

**好写法：**
```
Extract text and tables from PDF files, fill forms, merge documents. Use when working with PDF files or when user mentions PDFs, forms, or document extraction.
```

**坏写法：**
```
Helps with documents.
```

坏的description让AI无法区分这个skill和其他文档skill。

### 3. 步骤清单化
每个skill都按 Phase 1 → Phase 2 → Phase 3 组织，每一步有明确的：
- 进入条件（"Do not proceed until..."）
- 输出条件（checklist）
- 错误处理（"If X fails, do Y"）

### 4. 工具无关
skill不绑定特定工具/平台。让任何Agent都能执行。

### 5. 经验教训放在最前面
不要在细节深处才说"注意"。把最大的坑写在开头靠前位置。

## SKILL.md 模板

```markdown
---
name: <kebab-case-name>
description: <一句话能力说明 + Use when [触发条件]>
---

# <Skill 名称>

[开场一句话：这个skill解决什么问题]

## [核心流程]

### Phase 1 — [阶段名称]
[具体步骤]

### Phase 2 — [阶段名称]
[具体步骤]

## 注意事项

[常见陷阱]

## 参考
[引用 references/ 中的文件]
```

## 白泽对照

白泽现有skill多数太长（content-automation-pipeline的SKILL.md >500行）。
后续优化方向：把长skill拆成 主干SKILL.md（~100行）+ references/ 细文件 的结构。
