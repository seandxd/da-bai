# 中文平台Cookie登录态获取指南

> 适用场景：小红书、知乎、百度等需要登录才能通过bb-browser或Hermes browser获取数据的中国网站

## 问题背景

bb-browser site adapter 和 Hermes browser 都需要登录态才能访问部分中国平台。但这些都是无头浏览器（headless Chrome），没有图形界面，无法像普通浏览器一样手动登录。

已知的受限平台（2026-05-02实测）：
| 平台 | 适配器 | 失败原因 |
|------|--------|---------|
| 知乎 | zhihu/hot | HTTP 401（需登录） |
| 知乎 | zhihu/search | HTTP 403（需登录） |
| 小红书 | xiaohongshu/search | 提示 Not logged in + IP risk 300012 |
| 百度 | baidu/search | daemon HTTP 400（fetch error，与登录无关） |
| 豆瓣 | douban/movie-hot | daemon HTTP 400 |

**免登录可用的平台**（无需处理）：
- 今日头条热榜 (toutiao/hot) ✅
- 微博热搜 (weibo/hot) ✅
- B站热门/排行榜 (bilibili/popular, bilibili/ranking) ✅
- 36氪快讯 (36kr/newsflash) ✅
- V2EX (v2ex/hot) ✅
- 虎扑 (hupu/hot) ✅

## 两个Chrome实例的隔离问题

**关键**：bb-browser daemon 和 Hermes browser 工具使用的是**不同Chrome实例**，各有独立user-data目录。

| 实例 | 端口 | user-data目录 |
|------|------|------|
| bb-browser Chrome | 19825 | /tmp/chrome-bb-data |
| Hermes browser Chrome | 动态分配 | /tmp/agent-browser-chrome-{uuid} |

**结论**：用Hermes browser登录不会影响bb-browser的登录态。反之亦然。如果需要两边都有登录态，需要分别操作。

## 推荐方案：Cookies

### ❌ 不推荐：直接给密码
谷主原本想直接给账号密码登录，但：
1. 密码明文保存在日志文件（/opt/data/logs/）和会话文件中
2. 无头Chrome登录中文平台时会触发图片验证码（DeepSeek模型不支持看图）
3. 小红书会被IP风控拦截（error_code=300012）

### ✅ 推荐：F12导出Cookies

从用户已登录的Windows浏览器导出Cookie，粘贴给大白：

**步骤（Chrome浏览器）：**
1. 在已登录的页面上按 `F12` 打开开发者工具
2. 点顶部的 **Application**（应用）标签页
3. 左侧菜单 **Cookies** → 点网站域名（如 `www.zhihu.com`）
4. 右键任意一行 → **Copy All**
5. 粘贴到飞书发送给大白

**注意事项：**
- Cookie包含登录凭证，用完可要求大白销毁
- Cookie会自然过期，不需要手动清理
- 最安全的做法：注册一个采集专用小号来导出Cookie

### 🥇 最推荐：注册采集专用小号
专门注册一个"数字实习生"小号，跟个人账号完全隔离，授权给采集工具使用。

## Cookie注入方案（待实施时参考）

当获取到Cookie后，需要注入到headless Chrome。有两种方式：

### 方案A：通过Chrome DevTools Protocol (CDP) 注入
```bash
# 使用 bb-browser 的 eval 功能注入 cookie
npx bb-browser eval "document.cookie = 'name=value; path=/; domain=.zhihu.com'"

# 或者批量注入（需要写脚本遍历所有cookie键值对）
```

### 方案B：直接写入Chrome的Cookies SQLite数据库
```bash
# 找到用户数据目录下的Cookies文件
# /tmp/chrome-bb-data/Default/Cookies (SQLite格式)
# 直接用sqlite3写入
```

### 方案C：用bb-browser的cookie注入功能
查看最新文档：`bb-browser --help` 或 `bb-browser cookie --help`
