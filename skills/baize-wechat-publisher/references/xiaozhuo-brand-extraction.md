# 小琢品牌排版提取与复用

## 背景

用户有小琢设计的品牌排版样式，存储在公众号草稿箱的历史文章中。
大白的品牌引擎（baize.py）生成的是另一套样式。
**用户偏好用小琢排版**。

## 提取流程

### 1. 从草稿箱找到目标文章

```python
# 导航到草稿列表
token = re.search(r'token=(\d+)', page.url).group(1)
list_url = f'https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_list&type=10&action=list&token={token}'
page.goto(list_url, wait_until='domcontentloaded')
time.sleep(3)
```

### 2. 打开文章查看 HTML

用户手动在浏览器中点击目标草稿 → 进入编辑页。
或按标题关键词自动打开：

```python
page.evaluate(f"""
    const links = document.querySelectorAll('a[href*="appmsg_edit"]');
    for (const a of links) {{
        if (a.textContent.includes({json.dumps(keyword)})) {{
            a.click(); break;
        }}
    }}
""")
```

### 3. 提取编辑器 #1 的 HTML

```python
html_styles = page.evaluate("""
    document.querySelectorAll('.ProseMirror')[1]?.innerHTML || ''
""")

# 保存为模板
with open('references/xiaozhuo-template.html', 'w', encoding='utf-8') as f:
    f.write(html_styles)
```

### 4. 提取样式特征

同时提取标签、class、内联样式列表供分析：

```python
styles = page.evaluate("""
    const e = document.querySelectorAll('.ProseMirror')[1];
    if (!e) return {};
    const result = {};
    const tags = new Set();
    const classes = new Set();
    const inlineStyles = new Set();
    e.querySelectorAll('*').forEach(el => {
        tags.add(el.tagName);
        const c = el.getAttribute('class');
        if (c) c.split(/\\s+/).forEach(cl => classes.add(cl));
        const s = el.getAttribute('style');
        if (s) s.split(';').forEach(p => { const t = p.trim(); if(t) inlineStyles.add(t); });
    });
    return {
        tags: [...tags],
        classes: [...classes],
        inlineStyles: [...inlineStyles].slice(0, 50),
    };
""")
```

## 复用方式

### 方式 A：直接复用完整 HTML

把提取到的 `innerHTML` 当作模板，替换其中文本内容为新稿内容：

```python
template = Path('references/xiaozhuo-template.html').read_text(encoding='utf-8')
# 替换正文文本（保留样式结构）
new_html = template.replace('旧文章内容关键词', '新文章内容')
```

⚠️ 这种方式**只替换文字，保留样式**。如果有图文混排（图片），图片链接可能需要单独处理。

### 方式 B：参照样式构建新 HTML

根据提取的样式特征（颜色值、边框样式、背景色等），手动构造新的品牌 HTML。

## 注意事项

- 编辑器 #0（第一个 `.ProseMirror`）是摘要预览，**不能碰**
- 从草稿编辑页提取的 HTML 已经是 ProseMirror 内部格式，粘贴回去兼容性最好
- 图片使用的是微信 CDN 链接（如 `https://mmbiz.qpic.cn/...`），可能因权限问题在新文章中不显示
- 如果用户有新的内容格式要求（如新组件类型），需要在大白品牌引擎中新增对应组件
