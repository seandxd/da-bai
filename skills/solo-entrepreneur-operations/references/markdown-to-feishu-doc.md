# Markdown → 飞书文档创建流程

> 将一个本地 Markdown 文件转换为飞书知识库文档。
> 创建场景：将「大白使用手册.md」(10KB, 337行) 上传为飞书文档 (163 blocks, 17 batches)。

## 实现步骤

### 1. 获取凭据

Feishu 网关凭据在 `/opt/data/.env`，不是 `~/.hermes/.env`：

```python
env_path = "/opt/data/.env"
creds = {}
with open(env_path) as f:
    for line in f:
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            creds[k.strip()] = v.strip().strip("'\"")
```

### 2. 获取 Tenant Access Token

```python
data = json.dumps({"app_id": APP_ID, "app_secret": APP_SECRET}).encode()
resp = urllib.request.urlopen(urllib.request.Request(
    "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
    data=data, headers={"Content-Type": "application/json"}
))
token = json.loads(resp.read())["tenant_access_token"]
```

### 3. 创建空白文档

```python
resp = urllib.request.urlopen(urllib.request.Request(
    "https://open.feishu.cn/open-apis/docx/v1/documents",
    data=json.dumps({"title": "文档标题"}).encode(),
    headers=headers, method="POST"
))
doc_token = result["data"]["document"]["document_id"]
# URL: https://bytedance.feishu.cn/docx/{doc_token}
```

### 4. 解析 Markdown → Feishu Blocks

核心挑战：飞书 API 只支持有限 block 类型，需自行做 markdown-to-blocks 映射。

| Markdown 元素 | Feishu Block Type | 实现要点 |
|---------------|-------------------|---------|
| `# 标题` | heading3 (5) | 去掉 `# ` 前缀 |
| `## 小节` | heading4 (6) | 去掉 `## ` 前缀 |
| `---` 分隔线 | divider (22) | 空元素 |
| `- 列表项` | bullet (12) | 处理 `**粗体**` 和 `代码` |
| `> 引用` | text (2) | 加 `💬 前缀` 标识 |
| 表格 `\|...\|` | bullet (12) × N行 | 每行转成 `单元格1 → 单元格2` |
| ```代码块``` | text (2) with inline_code | 整段转为 code 样式 |
| `**粗体**` | text_element_style.bold=True | 正则 `\*\*(.+?)\*\*` 匹配 |
| `代码` | text_element_style.inline_code=True | 正则 `` `([^`]+)` `` 匹配 |

**文本解析 helper：**

```python
def parse_text_line(line):
    """Parse a line for **bold** and `code` markers, return list of text_run elements."""
    elements = []
    pos = 0
    while pos < len(line):
        m = re.search(r'\*\*(.+?)\*\*', line[pos:])
        code_m = re.search(r'`([^`]+)`', line[pos:])
        
        candidates = []
        if m: candidates.append(('bold', m.start(), m.end(), m.group(1)))
        if code_m: candidates.append(('code', code_m.start(), code_m.end(), code_m.group(1)))
        
        if not candidates:
            elements.append({"text_run": {"content": line[pos:], "text_element_style": {}}})
            break
        
        candidates.sort(key=lambda x: x[1])
        typ, start, end, content = candidates[0]
        
        if start > 0:
            elements.append({"text_run": {"content": line[pos:pos+start], "text_element_style": {}}})
        
        style = {}
        if typ == 'bold': style['bold'] = True
        elif typ == 'code': style['inline_code'] = True
        elements.append({"text_run": {"content": content, "text_element_style": style}})
        
        pos = pos + end
    
    return elements
```

### 5. 分批添加 Blocks

每次最多 ~10 个 blocks ，每批后 `time.sleep(0.3)` 避免限流：

```python
batch_size = 10
for i in range(0, len(blocks), batch_size):
    batch = blocks[i:i+batch_size]
    children = []
    for bt, elements in batch:
        block = {"block_type": bt}
        if bt == 2: block["text"] = {"elements": elements, "style": {}}
        elif bt == 5: block["heading3"] = {"elements": elements}
        elif bt == 6: block["heading4"] = {"elements": elements}
        elif bt == 12: block["bullet"] = {"elements": elements}
        elif bt == 22: block["divider"] = {}
        # ... 其他 block 类型
        children.append(block)
    
    req = urllib.request.Request(
        f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_token}/blocks/{doc_token}/children",
        data=json.dumps({"children": children}).encode(),
        headers=headers, method="POST"
    )
    result = json.loads(urllib.request.urlopen(req).read())
    status = "OK" if result.get("code") == 0 else f"ERR({result.get('code')})"
    print(f"Batch {i//batch_size + 1}: {status}")
    time.sleep(0.3)
```

### 6. 验证

检查每个 batch 的 `result.get("code") == 0`，非 0 表示该 batch 写入失败。

### 注意事项

| 陷阱 | 说明 | 解决 |
|------|------|------|
| `urllib.request` 而非 `requests` | 容器内可能没有 `requests` 库 | 用标准库 |
| `read_file` 是 Hermes tool，非 Python 函数 | 不能在脚本里直接用 | 用 `open()` 标准文件读取 |
| Block type ID 从 1 开始 | 2=text, 3=heading1, 4=heading2, 5=heading3, 6=heading4, 12=bullet, 15=ordered, 22=divider | 显式对照表 |
| 中文引号 `""` 破坏 Python 字符串 | 自动转义或用 `「」` 替代 | `strip()` 和 `replace()` 预处理 |
| 限流 (rate limit) | 批量连续写入可能触发 | 每批后 `time.sleep(0.3)` |
| Token 有效期 ~2 小时 | 超时 403 | 重新获取 token |

## 完整脚本模板

```python
import json, urllib.request, time, os, re

# 1. 读凭据
env_path = "/opt/data/.env"
creds = {}
with open(env_path) as f:
    for line in f:
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            creds[k.strip()] = v.strip().strip("'\"")
APP_ID, APP_SECRET = creds["FEISHU_APP_ID"], creds["FEISHU_APP_SECRET"]

# 2. 获取 token
data = json.dumps({"app_id": APP_ID, "app_secret": APP_SECRET}).encode()
token = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
    data=data, headers={"Content-Type": "application/json"}
)).read())["tenant_access_token"]
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

# 3. 创建文档
resp = urllib.request.urlopen(urllib.request.Request(
    "https://open.feishu.cn/open-apis/docx/v1/documents",
    data=json.dumps({"title": "文档标题"}).encode(), headers=headers, method="POST"))
doc_token = json.loads(resp.read())["data"]["document"]["document_id"]
print(f"Doc: https://bytedance.feishu.cn/docx/{doc_token}")

# 4. 读取 markdown
with open("path/to/file.md") as f:
    lines = f.read().split("\n")

# 5. 解析为 blocks (参考第4节)
blocks = []  # [(block_type, elements), ...]

# 6. 批量写入
for i in range(0, len(blocks), 10):
    # ... 构建 children 列表
    req = urllib.request.Request(...)
    json.loads(urllib.request.urlopen(req).read())
    time.sleep(0.3)

print("Done!")
```
