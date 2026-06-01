# Google News RSS 搜索技术（web_search 备选方案）

当 `web_search` 工具不可用时，使用 Google News RSS 作为实测可靠的备选方案。

## 核心原理

Google News 提供 RSS feed，返回标准 XML 格式，无需 JavaScript、API Key、付费。仅需 Python 内置库 `urllib`（无需安装第三方包）。

## 标准请求模板

```python
import urllib.request, urllib.parse, re

def search_google_news(query, num=7):
    encoded = urllib.parse.quote(query)
    url = f"https://news.google.com/rss/search?q={encoded}&hl=zh-CN&gl=CN&ceid=CN:zh-Hans"
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9',
    })
    resp = urllib.request.urlopen(req, timeout=15)
    html = resp.read().decode('utf-8', errors='replace')
    
    titles = re.findall(r'<title>(.*?)</title>', html, re.DOTALL)
    # Skip first title (feed title = "Google 新闻")
    for i in range(1, min(len(titles), num+1)):
        title = titles[i].strip()
        title = re.sub(r'<!\[CDATA\[(.*?)\]\]>', r'\1', title)
        print(f"[{i}] {title}")
```

## URL 参数详解

| 参数 | 值 | 说明 |
|------|-----|------|
| `q` | URL编码的搜索词 | 支持中文、英文检索 |
| `hl` | `zh-CN` | 界面语言 |
| `gl` | `CN` | 地理区域（获取中国相关结果） |
| `ceid` | `CN:zh-Hans` | 国家和语言组合ID |

## Headers 关键点

- `User-Agent` 必须设置为桌面浏览器 UA，否则 Google 返回 403
- `Accept-Language: zh-CN,zh;q=0.9` 对中文搜索至关重要
- `Accept-Encoding: identity` 可选，防止压缩导致的乱码

## 解析说明

RSS XML 结构简单，可通过正则直接提取：
- `<title>`：文章标题（第一个是 feed 标题 "Google 新闻"，需跳过）
- `<link>`：Google News 重定向链接（可直接用，会自动跳转至原文）
- RSS 响应中不含原文摘要/摘要片段，标题是主要信息源

## 2026-05-04 实测更新：Google News RSS 已被验证为最可靠的来源

**2026-05-04 全5领域批量测试结果：**
- 在地文化 IP活化: ✅ 20条+结果（山东IP活化、惠安女IP、蔡襄文化园等）
- AIGC/AI文创: ✅ 19条结果（爱奇艺AIGC中心、百度城市联赛、版权争议等）
- 研学旅行: ✅ 16条结果（人民日报分析、监管滞后报告、暑期产品预热等）
- 文旅IP数字化: ✅ 18条结果（宁波300亿、数字中国文旅赛道、山西方案等）
- AI-OPC个体创业: ✅ 20条结果（新华网专题、海淀政策、OPC爆发等）
- **总计**: ~100条有效结果，全部5个领域搜索正常

**当前优先级建议**：Google News RSS 已从曾经的"第四备选"升级为"第二优选"（仅次于 bb-browser site adapter），排在HTTP API curl和Bing Desktop UA之前。

## 已知限制

1. 返回结果上限约 20-30 条（取决于关键词热度）
2. 不包含正文摘要/片段，只有标题
3. 链接是 Google News 重定向 URL，不是源站直链
4. 冷门/细分关键词可能返回空结果
5. 无法搜索特定平台（微信/知乎/小红书）——只能搜全网新闻

## 实测有效查询示例（2026-05-02）

| 领域 | 搜索词 | 结果数 |
|------|--------|--------|
| 在地文化/IP活化 | `在地文化 IP 活化` | 7+ 条 |
| AIGC/AI文创 | `AIGC 文创 AI创作` | 7+ 条 |
| 研学旅行 | `研学旅行 趋势` | 7+ 条 |
| 文旅IP数字化 | `文旅 IP 数字化 2026` | 7+ 条 |
| AI个体创业 | `个体创业 AI 工具 2026` | 7+ 条 |
| 非遗数字化 | `在地文化 非遗 数字化 2026` | 5+ 条 |
| AIGC短视频 | `AIGC 短视频 文创 爆款` | 5+ 条 |
| 数字藏品文旅 | `数字藏品 文旅 IP 2026` | 5+ 条 |
| OPC一人公司 | `一人公司 OPC 创业 新趋势` | 5+ 条 |
| 文旅元宇宙 | `文旅 元宇宙 2026` | 5+ 条 |
