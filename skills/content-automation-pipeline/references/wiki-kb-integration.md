# Wiki知识库集成指南（内容流水线用）

> 白泽知识库（D:/hermes-memory/wiki/）是内容创作流水线的结构化知识来源。
> 写稿前先查wiki，再查archive/查原文，最后才考虑全网搜索。

## wiki能提供什么

| 内容类型 | 来源 | 用途 |
|:--------|:-----|:-----|
| [[白泽造物]]公司档案 | entities/ | 品牌对齐检查、落款确认 |
| [[谷主]]人设 | entities/ | 发声身份定位、内容风格对齐 |
| [[趋势雷达]]系统说明 | concepts/ | 需要引数据时直接取 |
| [[四更内容体系]] | concepts/ | 检查当前文章属于哪一更 |

## 写作工作流中的位置

```
开始写稿
  ↓
① 查wiki → 确认品牌定位、对齐已有观点、避免重复
  ↓
② 查archive → 翻原文确认事实、找案例细节
  ↓
③ 写稿 → 内容流水线流程
  ↓
④ 归档 → 新观点/案例可更新回wiki
```

## 查wiki的方法

```bash
# 读索引看有什么页面
cat "D:/hermes-memory/wiki/index.md"

# 搜实体
search_files "某个实体" path="D:/hermes-memory/wiki/entities/"

# 搜概念
search_files "某个主题" path="D:/hermes-memory/wiki/concepts/"
```

## 写完稿后

如果稿件产生了新的、值得记录的知识点（新案例、新观点、新方法论），更新回wiki：

- 新实体 → entities/建新页
- 新概念 → concepts/建新页
- 现有页面有新信息 → 追加更新 + bump updated日期
- 更新 index.md 和 log.md
