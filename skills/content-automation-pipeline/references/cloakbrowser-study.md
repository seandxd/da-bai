# CloakBrowser 防检测浏览器工具研究 + 实战用法

> 研究日期：2026-05-08 | 实战验证：2026-05-10
> 来源：今日头条文章「今天 GitHub 再次被 Agent 和本地 AI 军团屠榜」+ 实际采集验证

## 项目概要

**定位**：C++层修改Chromium源码的防检测浏览器，替代Playwright用于反爬虫场景
**安装**：`pip install cloakbrowser`（已安装于 `/tmp/cloak-venv/`）
**核心切换**：把 `from playwright.sync_api import sync_playwright` 换成 `from cloakbrowser import launch`
**版本**：v0.3.27 | Chromium 146.0.7680.177.3（已缓存在 `~/.cloakbrowser/`）

## 关键能力

| 检测项 | Playwright | CloakBrowser |
|--------|-----------|-------------|
| reCAPTCHA v3 | 0.1（机器人） | 0.9（人类） |
| Cloudflare Turnstile | ❌ 失败 | ✅ 通过 |
| CDP检测 | 被检测 | ✅ 检测不到 |
| TLS指纹 | 不匹配 | ✅ 匹配Chrome |
| 综合通过率 | 0/30 | 30/30 |

## 技术原理

- 57个C++源码级补丁：Canvas/WebGL/音频/字体/GPU/屏幕/WebRTC/网络时序/自动化信号
- humanize=True：鼠标轨迹、键盘节奏、滚动模式模拟
- 自托管浏览器配置管理器（替代Multilogin/GoLogin）

## 🎯 实战用法（2026-05-10验证通过）

### 激活虚拟环境

```bash
source /tmp/cloak-venv/bin/activate
```

### 读取头条文章（同步API，不能用于async）

```python
import cloakbrowser

def main():
    browser = cloakbrowser.launch(headless=True)
    page = browser.new_page()
    
    # 1. 打开文章链接
    page.goto('https://m.toutiao.com/is/xxxx/')  # 或完整URL
    page.wait_for_timeout(3000)  # 等待JS渲染
    
    # 2. 滚动触发懒加载
    page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
    page.wait_for_timeout(2000)
    
    # 3. 提取全文（文章内容在innerText中）
    all_text = page.evaluate("""() => {
        return document.body.innerText;
    }""")
    
    # 4. 获取最终URL（头条短链接会302重定向）
    final_url = page.url
    print(f'最终URL: {final_url}')
    
    browser.close()

main()  # 同步调用，不用asyncio
```

### 头条文章特点

- 移动端 `m.toutiao.com/is/xxxx/` 短链接会302跳转到 `www.toutiao.com/article/数字/`
- 页面内容通过JS动态渲染，不能用curl/webclaw抓取
- 文章正文在 `document.body.innerText` 中，不在特定DOM选择器内
- 需 `scrollTo` 触发懒加载才能获取全部内容
- 标题可通过 `page.title()` 或 `document.title` 获取

### 常见用法

```python
# 获取标题
title = page.title()
# 或
title = page.evaluate('document.title')

# 获取最终URL
final_url = page.url

# 获取全部正文
all_text = page.evaluate('document.body.innerText')

# 保存到文件
with open('/path/to/output.txt', 'w', encoding='utf-8') as f:
    f.write(all_text)
```

## ⚠️ 已知陷阱

1. **同步API**：CloakBrowser内部使用playwright sync API，在asyncio环境中调用会报错（"Please use the Async API instead"）。必须在同步函数中调用。
2. **首次启动慢**：首次启动需要下载Chromium到 `~/.cloakbrowser/`（~200MB），第二次开始直接使用缓存。
3. **虚拟环境**：必须 `source /tmp/cloak-venv/bin/activate` 后再执行Python脚本，否则找不到cloakbrowser。
4. **超时控制**：头条页面加载可能较慢（含大量JS），`wait_for_timeout(3000)` 是经验值，慢网络时需增加到5000ms。

## 入口词

防检测浏览器、爬虫反封、浏览器指纹、Cloudflare bypass、Playwright替代、今日头条采集
