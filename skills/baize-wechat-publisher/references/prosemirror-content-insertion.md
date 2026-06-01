# ProseMirror 内容插入方案

微信公众平台 2026 年版编辑器使用 **ProseMirror** 架构，非传统 textarea 或 contentEditable 直接操作。

## 核心发现

### 双编辑器结构

页面中有**两个** `.ProseMirror` 元素：

| 索引 | class | 用途 | 特性 |
|:---|:------|:-----|:-----|
| `0` | `ProseMirror` | 摘要/预览面板 | 初始 0-38 字符占位符。**动它→标题框被污染！** |
| `1` | `ProseMirror ProseMirror-focused` | **正文编辑器** | 需要填写内容的目标。初始含 8-300 字符模板 |

> ⚠️ **致命陷阱**：往编辑器 #0 粘贴内容后，保存时编辑器 #0 的内容会**同步到标题框**，导致标题变成全篇正文。
>
> 修复：每次操作后**必须验证标题框**长度。如果标题长度 > 30 字，立即清空编辑器 #0 并重新填写标题。

### 标题框的处理

`textarea#title` 是 Vue 绑定的，直接 `.value = x` 不触发 Vue 更新。

```javascript
// ✅ 正确：原生 setter + 事件触发
const nativeSetter = Object.getOwnPropertyDescriptor(
    window.HTMLTextAreaElement.prototype, 'value'
).set;
nativeSetter.call(textarea, '标题文字');
textarea.dispatchEvent(new Event('input', {bubbles: true}));
textarea.dispatchEvent(new Event('change', {bubbles: true}));

// ✅ 更稳妥：逐字输入
const text = '标题';
for (let i = 0; i < text.length; i++) {
    textarea.value = text.substring(0, i + 1);
    textarea.dispatchEvent(new Event('input', {bubbles: true}));
}
textarea.dispatchEvent(new Event('change', {bubbles: true}));
```

### 正确的粘贴方式（只操作编辑器 #1）

```javascript
const editors = document.querySelectorAll('.ProseMirror');
const editor = editors[1];  // ← 关键：只操作第二个

editor.focus();
editor.innerHTML = '';

const dt = new DataTransfer();
dt.setData('text/html', htmlContent);
dt.setData('text/plain', htmlContent.replace(/<[^>]+>/g, '').trim());

const event = new ClipboardEvent('paste', {
    clipboardData: dt,
    bubbles: true,
    cancelable: true
});
editor.dispatchEvent(event);
```

### 字体大小问题（2026.5.22 验证）

**核心发现**：ProseMirror 的 `paste` 事件处理器在解析 HTML 时，可能**不保留** inline `font-size` 样式。表现为：
- 品牌引擎输出的 `<p style="font-size:15px;color:#3C3C3C;">` → 粘贴后 font-size 可能被忽略
- 用户反馈"字体太大了"可能原因是：ProseMirror 内部有自己的字号机制，inline font-size 被覆盖或叠加

**推荐策略**：
1. **首选**：完全不带 `font-size` 的纯语义 HTML，让微信编辑器使用默认字号
2. **次选**：只带颜色/背景的 HTML（这些在粘贴时通常保留），不写字号
3. **不推荐**：带 `font-size:XXpx` 的内联样式

示例对比：

```html
<!-- ❌ 问题版：inline font-size -->
<p style="font-size:15px;color:#8B5E3C;line-height:1.75;">正文内容</p>
<!-- 粘贴后字号可能异常 -->

<!-- ✅ 推荐版：不带字号 -->
<p style="color:#8B5E3C;">正文内容</p>
<!-- 微信编辑器用默认字号处理 -->
```

### 保存按钮定位

2026 年版微信编辑器的保存按钮定位难度在于它是**文字节点**而非有规律的选择器。

```javascript
// ✅ 可靠方案：遍历所有 a/button/span 找文字匹配
const all = document.querySelectorAll('a, button, span');
for (const el of all) {
    if (el.textContent.trim() === '保存为草稿') {
        el.click();
        break;
    }
}
```

已验证 `span` 元素上的 `click()` 有效。

### 标题污染检测（session 标准检查）

每次填充操作后执行：

```python
# 检查标题是否被污染
title_val = page.evaluate("document.querySelector('textarea#title')?.value || ''")
if len(title_val) > 30:
    print('⚠️ 标题被污染！长度={len(title_val)}，预期≤30')
    # 恢复：清空编辑器 #0 + 重新填写标题
    page.evaluate("document.querySelectorAll('.ProseMirror')[0].innerHTML = ''")
    # 重新填标题...
```

## 实操流程

```python
def fill_draft_properly(page, title, html_content):
    """完整安全的草稿填写流程"""
    # 1. 导航到新建图文
    token = re.search(r'token=(\d+)', page.url).group(1)
    page.goto(
        f'https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit&action=edit&type=10&isMul=0&isNew=1&token={token}',
        wait_until='domcontentloaded'
    )
    time.sleep(3)
    
    # 2. 填标题（带污染检测）
    page.evaluate(f"""...""")  # 逐字输入
    
    # 3. 验证标题纯度高
    title_check = page.evaluate("document.querySelector('textarea#title')?.value")
    assert len(title_check) < 30, f"标题被污染: {len(title_check)}字"
    
    # 4. 只填编辑器 #1（正文编辑器）
    page.evaluate(f"""
        const editors = document.querySelectorAll('.ProseMirror');
        const editor = editors[1];
        editor.innerHTML = ''; editor.focus();
        // ... ClipboardEvent paste
    """)
    
    # 5. 再次验证标题未被污染
    # 6. 点保存
    # 7. 最终检查
```
