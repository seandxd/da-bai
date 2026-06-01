# Bing Desktop UA 搜索方案（bb-browser + Google RSS 不可用时的第三回退）

> 适用场景：bb-browser daemon 未响应，Google News RSS 连接超时，且无 browser/browser_navigate 工具可用。

## ⚠️ 2026-05-04 状态更新：Bing Desktop UA 已被CAPTCHA全面拦截

截至2026-05-04测试，Bing（cn.bing.com）已对所有爬虫请求（包括Desktop UA和Mobile UA）返回CAPTCHA验证页面，`b_caption` 提取结果为空。

**当前状态**：❌ 不可用（已被全面反爬拦截）
**替代方案**：优先使用 Google News RSS（已验证可靠，见 references/google-news-rss-search.md）

## 环境探测

先确定哪些搜索引擎可达：
```bash
curl -s -o /dev/null -m 5 -w "%{http_code}" https://www.bing.com
curl -s -o /dev/null -m 5 -w "%{http_code}" https://www.google.com
curl -s -o /dev/null -m 5 -w "%{http_code}" https://lite.duckduckgo.com
```
- Bing 通常返回 200（可达）
- Google 返回 000（不可达）
- DuckDuckGo Lite 也常超时

## 核心方案：Bing Desktop UA + Python <div class="b_caption"> 提取

### 原理
Bing 在 Desktop User-Agent 下返回的 HTML 包含完整的搜索结果，其中新闻资讯类的片段位于 `<div class="b_caption">` 内的 `<p class="b_lineclamp2">` 标签中。可以通过 Python 正则直接从 HTML 提取。

### 标准脚本模板

```python
import urllib.request, urllib.parse, re

def bing_search(query):
    """Search Bing and extract captions (news snippets)"""
    encoded = urllib.parse.quote(query)
    url = f"https://www.bing.com/search?q={encoded}&setlang=zh-Hans"
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        'Accept-Language': 'zh-CN,zh;q=0.9',
    })
    resp = urllib.request.urlopen(req, timeout=10)
    html = resp.read().decode('utf-8', errors='replace')
    
    captions = re.findall(r'<div class="b_caption"[^>]*>(.*?)</div>', html, re.DOTALL)
    results = []
    for cap in captions:
        p_tags = re.findall(r'<p[^>]*>(.*?)</p>', cap, re.DOTALL)
        for p in p_tags:
            snip = re.sub(r'<[^>]+>', '', p).strip()
            if snip and len(snip) > 30:
                results.append(snip[:250])
                break
    return results[:5]
```

### 调用示例
```python
results = bing_search("文旅数字化 转型 2026 政策")
for r in results:
    print(f"  • {r}")
```

## 两种 UA 的效果差异

| User-Agent | 返回内容 | 适用场景 |
|-----------|---------|---------|
| **Desktop UA** (Windows Chrome) | 新闻站点（腾讯、网易、36氪等）的完整摘要片段，含发布时间 | **首选**：获取新闻资讯 |
| **Mobile UA** (Android Chrome) | 主要返回知乎链接及摘要，含实时商业数据 | 备选：需要知乎或移动端内容时 |

**实测**：Desktop UA 返回的 captions 包含腾讯网、中国政府网、digitalchina.gov.cn 等新闻网站的摘要，且带发布时间（如 "1 天前"、"2026年4月8日"）。Mobile UA 则偏向知乎、移动版页面。

## 已知限制
1. 返回的 snippet 不含标题，只有简要摘要（约 150-250 字）
2. 发布日期以相对时间（"1 天前"）或绝对日期（"2026年4月8日"）两种格式出现
3. 冷门细分领域的结果量较少（2-5条）
4. Bing 的 `b_algo` 结构在这个 UA 下不包含 h2 标签标题，无法直接获取文章标题
5. 部分搜索结果仍是百度百科/百度知道等低质内容，需手动过滤
6. timeout=10 秒，复杂查询可能需要更长时间

## 优先级提醒
此方案是**第三级回退**，仅在以下顺序均失败后使用：
1. ✅ bb-browser site adapter（优先）
2. ✅ HTTP API curl（今日头条/微博/36氪直接用JSON）
3. ✅ Bing Desktop UA（此方案）
4. ❌ Google News RSS（此环境常超时）
