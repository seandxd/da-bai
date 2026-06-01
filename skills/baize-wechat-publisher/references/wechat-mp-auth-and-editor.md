# 微信公众平台 · 认证与编辑器细节

> 踩坑记录：Playwright 自动化操作微信公众平台的技术细节

---

## 一、Session 认证机制

微信公众平台的登录状态由两个层面维护：

### 1.1 Cookie 层

关键 cookie：
- `slave_sid` — 会话ID，核心认证凭证
- `slave_user` — 用户标识（`gh_xxx` 格式）
- `data_ticket` — 数据票据
- `bizuin` — 公众号账号ID
- `token` — URL参数中的会话token（非存储，动态生成）

首次 `cli.py login` 扫码后，Playwright 持久化上下文的 `user_data_dir` 自动保存 cookies。同时备份到 `weixin_session.json`。

### 1.2 Token 层

**关键发现**：直接跳转 `appmsg?t=media/appmsg_edit&action=edit&type=10&isMul=0&isNew=1` 会返回"请重新登录"页面，即使 cookie 有效。

**原因**：该页面需要 URL 参数 `&token=xxx`。这个 token 与 cookie 关联，必须从首页 `/cgi-bin/home` 的 URL 中提取。

**解决方案**（deaft.py 中的 create_draft）：
```python
import re
# ensure_logged_in() 之后，page 在首页
token_match = re.search(r'token=(\d+)', page.url)
token = token_match.group(1) if token_match else ""

draft_url = f"https://mp.weixin.qq.com/cgi-bin/appmsg?" \
            f"t=media/appmsg_edit&action=edit&type=10&isMul=0&isNew=1&token={token}"
page.goto(draft_url, wait_until="domcontentloaded")
```

注意：WeChat 平台在部分页面会隐藏 token 值为 `***`，但实际的 URL 对象中包含真实值。

### 1.3 Session 过期

- 扫码后 session 通常持续数小时
- **如果强制杀掉 Chrome 进程** → session 可能失效，需重新扫码
- `login` 命令会自动检测登录状态并触发重新扫码

### 1.4 Chrome 实例冲突与调试端口

当 Playwright 用 `channel='chrome'` 启动时，如果系统已有 Chrome 在运行（比如用户正在浏览网页），会导致 `TargetClosedError`。**必须先把所有 Chrome 进程杀掉再启动 Playwright。**

```powershell
Stop-Process -Name chrome -Force -ErrorAction SilentlyContinue
```

**调试端口（crash 恢复）**：使用 `--remote-debugging-port=9222` 后，即使脚本崩溃也可以重新连上同一个浏览器：

```python
ctx = p.chromium.launch_persistent_context(
    user_data_dir=profile, headless=False, channel="chrome",
    args=["--remote-debugging-port=9222"],
    timeout=60000,
)

# 脚本崩溃后，可用 playwright connect_over_cdp 恢复：
# from playwright.sync_api import sync_playwright
# with sync_playwright() as p:
#     browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
#     page = browser.contexts[0].pages[0]
```

---

## 二、Playwright evaluate 安全传参

### ❌ 错误做法（字符串注入危险）

```python
# 标题含特殊字符时 JS 语法错误
page.evaluate(f"document.querySelector('#title').value = '{title}'")

# HTML内容含反引号时 JS 模板字面量解析错误
editor_body.evaluate(f"element => element.innerHTML = `{html_content}`")
```

### ✅ 正确做法

```python
# 传数组结构给 Playwright 的 arg 参数
page.evaluate(
    """([selector, value]) => document.querySelector(selector).value = value""",
    [SELECTORS["title_input"], title]
)

# element.evaluate 传第二个参数
editor_body.evaluate(
    "(el, html) => { el.innerHTML = html; }",
    html_content
)

# page.evaluate 单参数
page.evaluate(
    """(html) => {
        const editor = document.querySelector('[contenteditable="true"]');
        if (editor) editor.innerHTML = html;
    }""",
    html_content
)
```

规则：**永远通过 Playwright 的 `arg` 参数传值，绝不拼接到 JS 代码字符串里。**

---

## 三、编辑器 DOM 结构（2026年确认）

**重要更正**：微信公众平台的编辑仍基于 UEditor，并非 ProseMirror 架构。之前遇到的「请重新登录」问题由缺少 `token` 参数导致，不是编辑器迁移。

### 3.1 编辑页（新建图文）DOM 特征

通过 `depth-first walk` 扫描（2026-05-22 获得），已确认的可用元素：

```python
# 一、标题输入区
# 选择器：.js_main_title
#   - 可见且非空
#   - 内含 input 或 textarea（替代了旧的 #activity_name）

# 二、正文编辑面板
# 选择器：#editor_pannel.appmsg_edit_mod.primary.appmsg_input_area
#   可见文本："0/64\n从这里开始写正文\n\n\n拖拽或选"
#   - 字符计数器 + 富文本编辑器
#   - 内部嵌入 UEditor iframe

# 三、UEditor 相关元素（编辑仍用 UEditor）
# class 含 edui-default：
#   #linkmenu_root.edui-default — 超链接菜单弹窗
#   #qrcode2profile_root.edui-default — 公众号名片转换
#   旧选择器 iframe[src*='ueditor'] 可能仍部分有效

# 四、侧边栏文章列表
# 选择器：#js_side_article_list.article_item_list.appmsg_edit_container
#   可见文本："白泽造物\n标题\n增加一条 新建内容\n\n历"

# 五、多媒体工具栏
# 选择器：#js_media_list_box.media_list_box
#   可见文本："图片 视频 音频 超链接 小程序 模板 投票"
#   子元素：#js_media_list.tpl_list（图片/视频/音频）
#           #js_plugins_list.tpl_list（超链接/小程序/模板/投票/搜索/位置）

# 六、保存按钮
# 暂无固定选择器。在 document.querySelectorAll('a, button') 中遍历找
# innerText 含"保存"且 offsetParent !== null

# 七、其他可见元素
# #vue_app — Vue 应用挂载点
# #_js_announcement — 公告提示
# .weui-desktop-dialog — 弹窗
```

### 3.2 DOM 深度扫描脚本

```python
# 全面扫描编辑器页面的特征元素（depth ≤ 8）
page.evaluate("""() => {
    const results = [];
    function walk(el, depth) {
        if (depth > 8 || !el || el.nodeType !== 1) return;
        const tag = el.tagName.toLowerCase();
        const id = el.id ? '#' + el.id : '';
        const cls = (el.className && typeof el.className === 'string')
            ? '.' + el.className.split(/\\s+/).filter(Boolean).join('.') : '';
        const role = el.getAttribute('role') || '';
        const pl = el.getAttribute('placeholder') || '';
        const txt = (el.innerText || '').trim().slice(0, 30);
        const visible = el.offsetParent !== null;
        const rect = el.getBoundingClientRect();
        if (id || role || pl || el.isContentEditable || tag === 'input' || tag === 'textarea' ||
            (tag === 'iframe') || cls.includes('title') || cls.includes('editor') || cls.includes('rich')) {
            results.push({tag, id, cls: cls.slice(0,60), role, pl, txt: txt.slice(0,20),
                w: Math.round(rect.width), h: Math.round(rect.height), visible, depth});
        }
        Array.from(el.children).forEach(c => walk(c, depth+1));
    }
    walk(document.body, 0);
    return results;
}""")
```

### 3.3 选择器状态总表

| 区域 | 旧选择器 | 新选择器（2026.5） | 状态 |
|:----|:--------|:-----------------|:----:|
| 标题 | `#activity_name` | `.js_main_title`（内含 input） | ✅ |
| 正文编辑面板 | — | `#editor_pannel.appmsg_edit_mod` | ✅ |
| 正文 iframe | `iframe[src*='ueditor']` | 通用 `iframe` + `.edui-default` | ⚠️ |
| 作者 | `#author` | — | ❌ 未找到 |
| 封面 | `.cover_upload_btn` | — | ❌ 未找到 |
| 摘要 | `#digest` | — | ❌ 未找到 |
| 保存 | `a:has-text('保存')` | 遍历 `a, button` + 可见性检查 | ✅ |
| 多媒体面板 | — | `#js_media_list_box` | ✅ |
| 草稿列表 | — | `#js_side_article_list` | ✅ |

> **注意**：标题 `.js_main_title` 内部的 input 类型未完全确认。
> 需要通过开发者工具进一步检查其 tagName 和填充方式。可能为 `input` 或 `textarea`。

---

## 四、常见错误速查

| 错误信息 | 原因 | 修复 |
|:---------|:-----|:-----|
| `请重新登录` | 首页或草稿页检测到 session 失效 | 重新 `cli.py login` |
| `请重新登录` (只在 draft URL) | 缺少 token 参数 | 从首页 URL 提取 token 后拼接 |
| `Cannot set properties of null` | 选择器找不到 DOM 元素 | 检查编辑器 DOM 是否变化 |
| `SyntaxError: missing ) after argument list` | JS evaluate 字符串拼接 | 改用 Playwright arg 传参 |
| `An active lockfile is found` | Playwright 锁文件残留 | 删 `__dirlock` 或改用系统 Chrome |
| `TargetClosedError` | 已有 Chrome 进程在运行 | 先 `Stop-Process -Name chrome` |
