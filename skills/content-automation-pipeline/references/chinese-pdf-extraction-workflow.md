# 中文PDF文字提取工作流（Windows Environment）

> 2026-05-14验证通过。用于提取沙龙PPT/会议资料等中文PDF文档的文字内容。

## 环境

- OS: Windows 10/11
- 终端: git-bash (MSYS2)
- 推荐Python: `C:\Users\<user>\AppData\Local\Programs\Python\Python311\python.exe`
- 推荐PDF库: pymupdf (fitz)

## 工作流

### 1. 安装pymupdf（如未安装）

```bash
# 用清华镜像加速
/.../Python311/python.exe -m pip install pymupdf -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 处理文件路径

**问题**：git-bash中的`/c/Users/...`路径在Windows Python中不可用。
**解决**：先将PDF复制到Windows可访问的目录（如`C:\Users\<user>\AppData\Local\Temp\`）。

```bash
cp /c/Users/seanjob/.../*.pdf "C:\\Users\\seanjob\\AppData\\Local\\Temp\\filename.pdf"
```

### 3. 提取脚本

```python
import fitz
doc = fitz.open("C:\\Users\\seanjob\\AppData\\Local\\Temp\\filename.pdf")
print("Pages: " + str(len(doc)))
for i, page in enumerate(doc):
    text = page.get_text()
    print("\n=== Page " + str(i+1) + " ===")
    print(text[:3000] if text.strip() else "[No extractable text]")
```

### 4. 注意事项

- **中文编码**：pymupdf能处理中文字体嵌入的PDF，pdftotext在中文PDF上输出乱码
- **扫描件**：如果是扫描版PDF（图片而非文字），pymupdf无法提取文字，需用OCR工具
- **文件大小**：超过50页的PDF建议分页提取，避免输出过长
- **Windows路径**：git-bash的`/c/`前缀在Windows Python中不可用，需用完整Windows路径`C:\...`
- **引号问题**：PDF文件名含中文或特殊字符时，先用`cp`复制到简单路径

## 替代方案

当pymupdf不可用时：
- `pdftotext`（poppler-utils）：对英文PDF效果好，中文PDF大概率乱码
- `pdfminer.six`（Python库）：中文支持好但速度慢，适合小文件
