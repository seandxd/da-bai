# trend_radar.py

实际脚本位于：`~/AppData/Local/hermes/scripts/trend_radar.py`
包装器：`~/AppData/Local/hermes/scripts/run_trend_radar.sh`

## 当前数据源（Phase 2 — CloakBrowser 驱动）

| 源 | 引擎 | 状态 | 典型数量 |
|---|------|:----:|:-------:|
| 百度热搜 | CloakBrowser 渲染 + CSS提取 | ✅ | 15条 |
| B站热门 | CloakBrowser 渲染 + CSS提取 | ✅ | 10条 |
| 36氪快讯 | CloakBrowser 渲染 + CSS提取 | ✅ | 8~10条 |

> 注意：头条热榜已在 Phase 1→2 升级中被替换（API被反爬封锁），36氪接力。

## 输出格式

脚本 stdout 即为 cron 投递内容，no_agent 模式运行。所有时间以北京时间为准。

## 手动运行

```bash
cd ~/AppData/Local/hermes && bash scripts/run_trend_radar.sh
```

系统Python 3.11，运行时长约15-40秒（依赖网络和页面加载速度）。

## 要添加新源

编辑 `trend_radar.py`，在 `SOURCES` 字典中注册新的采集函数：

```python
SOURCES = {
    "🔍 百度热搜": fetch_baidu,
    "📺 B站热门": fetch_bilibili,
    "📡 36氪快讯": fetch_36kr,
    # 在这里加新源
}
```

新源的采集函数签名：`def fetch_xxx(page) -> list[str]`
- 参数：`page` 是 CloakBrowser 的 Page 对象
- 返回：字符串列表，每行一条（可含序号前缀）
- 失败时返回 `["⚠️ 错误描述"]`

## 采集器编写模板

```python
def fetch_new_source(page):
    \"\"\"新数据源 — CloakBrowser 渲染提取\"\"\"
    url = "https://example.com/hot"
    if not browser_fetch(page, url):
        return ["⚠️ 新源加载超时"]
    items = extract_texts(page, [
        '.title-class', 'a[title]',  # 优先精确选择器
    ], min_len=4, limit=10)
    # 过滤无关内容
    EXCLUDE = ['登录', '导航', '公告']
    items = [t for t in items if t.strip() and not any(kw in t for kw in EXCLUDE)]
    results = []
    for i, item in enumerate(items[:10], 1):
        results.append(f"{i}. {item}")
    return results if results else ["暂无数据"]
```

## 已知问题与排查

- **B站改版**：B站页面结构不定期变化。如果采集结果只剩导航/登录/"下载客户端"类内容，需更新 `fetch_bilibili` 中的 CSS 选择器。当前推荐的兜底方案：将 `a[title]` 放在选择器列表最前面（B站的热门视频链接都带 title 属性）。详细修复步骤见 trend-radar SKILL.md "采集常见坑及修复" 章节。
- **首次运行超时**：CloakBrowser 首次需下载 200MB Chromium，cron 的 no_agent 模式可能超时。手动跑一次脚本让下载完成后即可。
- **no_agent 模式限制**：脚本 stdout = 推送内容。不要有 print 之外的输出（如 traceback）。如果 exit code != 0，推送内容会显示"script failed"。
