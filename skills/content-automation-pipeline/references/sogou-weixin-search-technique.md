# 搜狗微信搜索采集技术参考

> **适用场景**：通过搜狗微信（weixin.sogou.com）搜索公众号文章
> **更新日期**：2026-05-22
> **关联适配器**：xianglian-hub.py, data-museum.py

## 接口地址

```
GET https://weixin.sogou.com/weixin?query={关键词}&type=2&page=1&ie=utf8
```

- `query`: 搜索关键词（需URL编码）
- `type`: 2=搜文章
- `page`: 页码

## 关键陷阱

### 1. URL 中文编码

`urllib.request` 不能处理含中文字符的 URL，必须手动编码：

```python
import urllib.parse
encoded = urllib.parse.quote(keyword, safe='')
search_url = f'https://weixin.sogou.com/weixin?query={encoded}&type=2&page=1&ie=utf8'
```

❌ 错误：`f'...query={keyword}...'`（含中文会报 `'ascii' codec can't encode characters`）

### 2. Headers 必须带 Accept-Language

```python
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept-Language': 'zh-CN,zh;q=0.9',
}
```

缺失 `Accept-Language` 可能导致返回空结果或非中文内容。

### 3. CAPTCHA 检测

搜狗可能返回验证码页面。HTML 中出现以下关键词即被拦截：

```python
CAPTCHA_KEYWORDS = ['验证码', 'antispider', '安全验证', '访问过于频繁']
```

CAPTCHA 出现时需要退回到浏览器方式（bb-browser / Chrome Bridge）。

### 4. HTML 提取正则

搜狗搜索结果页面结构（简化）：

```html
<ul class="news-list">
  <li>
    <div class="txt-box">
      <h3><a href="..." uigs="...">标题</a></h3>
      <p class="txt-info">摘要文字...</p>
      <div class="s-p">
        <span class="s2"><script>document.write(timeConvert('1608013835'))</script></span>
        ...
      </div>
    </div>
  </li>
  ...
</ul>
```

**提取模式**：直接用 `re.findall(r'<div class="txt-box">(.*?)</div>', html, re.DOTALL)` 即可。
不必匹配闭合的 `</li>` 或外层结构——搜狗HTML结构变化时外层结构可能变，但 `txt-box` 类名相对稳定。

**各字段提取**：

| 字段 | 正则 | 清理 |
|:----|:-----|:-----|
| 标题 | `r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>'` | 去 HTML 标签 |
| 链接 | 同上（第一组 href） | 搜狗跳转链接，非直链 |
| 摘要 | `r'<p class="txt-info"[^>]*>(.*?)</p>'` | 去 HTML 标签 |
| 时间 | `r'<span class="s2">(.*?)</span>'` | JS 渲染的时间戳（见下方说明） |

### 5. 时间戳问题

搜狗使用 JS 渲染发布日期。HTTP 抓取拿到的内容是：
```html
<script>document.write(timeConvert('1608013835'))</script>
```

这需要通过 JavaScript 执行的 `timeConvert` 函数才能转为可读日期。HTTP 方式无法获取实际日期。

**解决方案**：
- 如果需要日期字段，使用 `browser` 策略（bb-browser / Playwright）获取渲染后的页面
- 如果不需要准确日期，保留原始 `document.write` 内容，标注为"未解析"

### 6. HTML 实体解码

标题/摘要中可能出现 `&ldquo;`、`&rdquo;`、`&mdash;`、`&bull;` 等 HTML 实体，需要进行解码：

```python
import html
clean_title = html.unescape(raw_title)
```

## 浏览器方式（推荐用于生产环境）

当 HTTP 方式被 CAPTCHA 拦截或需要精确日期时，使用 bb-browser：

```bash
# 方式1：bb-browser site adapter
bb-browser site sogou/weixin "关键词" --json

# 方式2：opencli (需 Chrome Bridge 扩展)
opencli weixin search "关键词" -f json
```

**注意**：bb-browser 在无登录态时搜狗/微信可能同样触发验证码。

## 验证方法

```bash
# 测试 HTTP 方式
curl -sL --max-time 15 "https://weixin.sogou.com/weixin?query=%E6%95%B0%E6%8D%AE%E5%8D%9A%E7%89%A9%E9%A6%86&type=2&page=1&ie=utf8" \
  -H "User-Agent: Mozilla/5.0" \
  -H "Accept-Language: zh-CN,zh;q=0.9" \
  > /tmp/test.html 2>/dev/null

# 检查是否被拦截
grep -c "验证码\|antispider" /tmp/test.html  # 0=正常

# 检查是否拿到结果
grep -c "txt-box" /tmp/test.html  # >0=有结果
```
