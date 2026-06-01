# 稿件存档到飞书文档

## 快速使用（推荐）

一键将 markdown 文章转为飞书文档：

```bash
python3 /opt/data/skills/content-creation/content-automation-pipeline/scripts/feishu-create-doc.py /opt/data/content-monitor/文章.md
```

输出：飞书文档链接 + document_id。支持 #标题、##二级标题、**加粗**、*斜体*、---分割线、>引用。

## 当前状态（2026-05-12更新）

**已验证：飞书文档创建+内容写入+内容修改全部可用。** 使用 `cli_a97e93fee638dcbd` 应用的 tenant_access_token，可直接调用飞书文档API。

| 操作 | 状态 | 实测 |
|------|:----:|:----:|
| 创建文档 | ✅ | `docx/v1/documents` POST — 成功 |
| 写入内容块 | ✅ | `docx/v1/documents/{id}/blocks/{id}/children` POST — 成功 |
| 更新指定块 | ✅ | `docx/v1/documents/{id}/blocks/{block_id}` PATCH — 成功 |

## 完整存档流程

1. 稿件生成并完成质量检查后，保存到本地：`/opt/data/content-monitor/{文件名}.md`
2. 获取飞书 tenant_access_token
3. 创建飞书文档 → 获取 document_id
4. 写入内容块（分批发送，每批不超过50个block）
5. 返回文档链接到飞书对话框

## 飞书文档API参考

### 1. 获取 tenant_access_token

```
POST https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal
Content-Type: application/json

{
  "app_id": "cli_a97e93fee638dcbd",
  "app_secret": "{从/opt/data/.env读取}"
}
```

返回 `{"code":0, "tenant_access_token":"t-g10455...", "expire":7200}`

### 2. 创建文档

```
POST https://open.feishu.cn/open-apis/docx/v1/documents
Authorization: Bearer {token}
Content-Type: application/json

{"title": "文档标题"}
```

返回 `{"document_id": "RJzSdKRRnoVZtcxvkELcPshpnzg"}`

### 3. 添加内容块

```
POST https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children
Authorization: Bearer {token}
Content-Type: application/json

{
  "children": [
    {
      "block_type": 2,       # text
      "text": {
        "elements": [{"text_run": {"content": "正文内容"}}],
        "style": {}
      }
    },
    {
      "block_type": 4,       # heading2
      "heading2": {
        "elements": [{"text_run": {"content": "二级标题"}}]
      }
    },
    {
      "block_type": 22,      # divider
      "divider": {}
    }
  ]
}
```

### 4. 更新指定内容块

```
PATCH https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks/{block_id}
Authorization: Bearer {token}
Content-Type: application/json

{
  "update_text_elements": {
    "elements": [{"text_run": {"content": "新内容"}}]
  }
}
```

### Block Type 映射（有效值）
| block_type | 类型 | 说明 |
|-----------|------|------|
| 1 | page | 页面（根块），document_id == block_id |
| 2 | text | 正文段落（最常用） |
| 3-11 | heading1-9 | 一级到九级标题 |
| 12 | bullet | 无序列表项 |
| 13 | ordered | 有序列表项 |
| 17 | todo | 待办事项 |
| 22 | divider | 分割线 |
| 31 | inline_block | 行内块 |
| 32-37 | 表格等 | 高级块类型 |

**❌ 注意：block_type=15(quote)和block_type=16 不可用，会返回 field validation failed。引用效果用加粗text代替。**

### 重要边界
- **单次最多50个children块**，超过需分批发送
- Token有效期2小时，过期需重新获取
- 凭据在 `/opt/data/.env` 中：`FEISHU_APP_ID` + `FEISHU_APP_SECRET`
- API响应中的 `block_id` 完整写入，不要截断

## 完整代码示例（Python，用urllib不依赖requests）

```python
import json, urllib.request

TOKEN = "t-g10455ntYX6PJ3ICTAFHDLCR5BWVUVFFOGFJPLKJ"
DOC_ID = "RJzSdKRRnoVZtcxvkELcPshpnzg"

def txt(content, bold=False):
    elem = {"text_run": {"content": content}}
    if bold:
        elem["text_run"]["text_element_style"] = {"bold": True}
    return {"block_type": 2, "text": {"elements": [elem], "style": {}}}

def hr():
    return {"block_type": 22, "divider": {}}

blocks = [txt("段落1"), txt("段落2"), hr(), txt("加粗文字", bold=True)]

url = f"https://open.feishu.cn/open-apis/docx/v1/documents/{DOC_ID}/blocks/{DOC_ID}/children"
data = json.dumps({"children": blocks}).encode("utf-8")
req = urllib.request.Request(url, data=data, headers={
    "Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"
})
resp = urllib.request.urlopen(req)
result = json.loads(resp.read())
# result["code"] == 0 表示成功
```

更新block：
```python
url = f"https://open.feishu.cn/open-apis/docx/v1/documents/{DOC_ID}/blocks/{BLOCK_ID}"
data = json.dumps({"update_text_elements": {"elements": [{"text_run": {"content": "新内容"}}]}}).encode()
req = urllib.request.Request(url, data=data, headers={...}, method="PATCH")
```
