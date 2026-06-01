# 飞书知识库自动搭建

> 通过 Feishu Open API 批量创建文档，搭建结构化的知识库体系。
> 适用于：为一人公司/创业者建立私有的数字化知识中枢。

## 脚本位置

```
/opt/data/create_knowledge_base.py  ← 一次性执行脚本
```

## 工作原理

使用 Feishu docx API 批量创建文档并填充内容：

```
获取 tenant token (POST /auth/v3/tenant_access_token/internal)
    ↓
逐篇创建空白文档 (POST /docx/v1/documents)
    ↓
批量写入内容块 (POST /docx/v1/documents/{id}/blocks/{id}/children)
    ↓
输出每篇文档的 URL https://bytedance.feishu.cn/docx/{doc_id}
```

## 凭据位置

⚠️ 凭据在 `/opt/data/.env`，**不在** `~/.hermes/.env`：

```
FEISHU_APP_ID=cli_xxxxx
FEISHU_APP_SECRET=xxxxx
FEISHU_DOMAIN=feishu
```

## 内容块类型速查

| 类型 | ID | 代码示例 |
|------|----|---------|
| 正文 | 2 | `{"block_type": 2, "text": {"elements": [...], "style": {}}}` |
| 标题1 | 3 | `"heading1"` |
| 标题2 | 4 | `"heading2"` |
| 标题3 | 5 | `"heading3"` |
| 标题4 | 6 | `"heading4"` |
| 无序列表 | 12 | `"bullet"` |
| 有序列表 | 15 | `"ordered"` |
| 代码块 | 17 | `"code"` (`language: 49` = Python) |
| 分割线 | 22 | `"divider"` |

## 文本元素样式

```python
def text_run(content, bold=False, code=False):
    style = {}
    if bold: style["bold"] = True
    if code: style["inline_code"] = True
    return {"text_run": {"content": content, "text_element_style": style}}
```

## 每次批量最佳实践

- 每次 POST 10-15 个块
- 批次间 `time.sleep(0.2)`
- 检查 `result.get("code") == 0`
- Token 有效期约 2 小时

## 文档命名规范

采用两级前缀，方便排序和归类：

```
NN-类别 | 文档标题
```

示例：
```
01-方法论 | 谷主新五感框架
03-产品 | 预检诊断产品说明  
06-手册 | 飞书3招入门
```

## 本白泽造物知识库文档索引（完整版）

| 标题 | 文档ID | 创建轮次 |
|------|--------|---------|
| 🏠 索引主文档 | RQwhdgorHo43HUxm29UcLf50nsf | 首批 |
| 01-方法论 \| 谷主新五感框架 | NluNdZSdEonTOAxkpm3cNCuxnGv | 首批 |
| 01-方法论 \| 三级火箭产品模型 | Jqnid4lfdo1IG3xDvh0cvZD6nYd | 首批 |
| 01-方法论 \| 去AI味写作法则 | RiPkdw4OhoHjWTxKagLcACqanfe | 首批 |
| 01-方法论 \| 四步活法：从文化解码到生态闭环 | W4wPdBf3GonMcixfX3JcTaxangf | 补充 |
| 03-产品 \| 预检诊断产品说明 | K89gdgWI0oyvKIxrRftcrqFKnzh | 首批 |
| 03-产品 \| AI漫剧工业化导演特训班 | U5Eddgw9go1QgPx3zsScL5yOnSd | 补充 |
| 04-行业 \| IP活化案例与调研摘录 | LdZGd9db6oyBUvxsCqZcFBNUnSd | 首批 |
| 06-手册 \| 飞书3招入门（谷主版） | JwosdBuAxonSb5xD6odcOUoanWh | 首批 |
| 06-手册 \| 常见需求模板 | Hvv5dvUuLoi02RxXpNgchLbWnNc | 补充 |

### 专项文档

| 标题 | 文档ID | 用途 |
|------|--------|------|
| 路演分享PPT完整脚本（22页） | PqvcdQ7g5oNvkex8Q2ecRh8EnRn | 5/14路演 |
| IP数智活化共创工坊招生简章 | VJKcdwwlsoU5DgxrxW6c3n62nrc | 首期招生 |

## 辅助脚本目录

| 脚本 | 用途 |
|------|------|
| `/opt/data/create_knowledge_base.py` | 创建首批7份知识库文档 |
| `/opt/data/supplement_kb.py` | 补充创建四步活法、AI漫剧特训班、常见需求模板+更新索引链接 |
| `/opt/data/create_pitch_docs.py` | 创建路演脚本和招生简章两篇长文档 |
| `/opt/data/update_deai_doc.py` | 更新去AI味写作法则（追加禁止幻觉章节） |
| `/opt/data/fact_check.py` | 事实核查脚本（验证文档中的关键数据点） |

## 大型文档注意事项

长文档（50+ block）创建时注意：
- 分批写入：每批8-10个block，批次间 sleep(0.25)
- 标题+正文+分隔线交替，结构层次分明
- 每张Slide/每章节之间加 divisor(22) 分隔
- 批量创建时文本中的中英文引号要统一（''' 和 """ 会破坏Python语法）
