# Playwright 浏览器选择 · 系统 Chrome vs 内置 Chromium

> 问题：Playwright 内置 Chromium 下载总是失败（CDN网络慢 + 锁文件 bug）
> 解决方案：用 `channel='chrome'` 使用系统安装的 Chrome

---

## 两种方案对比

| 方案 | 做法 | 优缺点 |
|:----|:----|:------|
| ❌ 内置 Chromium | `playwright install chromium` | 需下载~300MB，CDN慢，锁文件bug多 |
| ✅ **系统 Chrome** | `channel='chrome'` | 零下载，直接使用已安装的 Chrome |

---

## 配置方法

在 `browser.py` 的 `launch_persistent_context` 调用中加入 `channel='chrome'`：

```python
# 之前（下载 Playwright Chromium，下载失败）
launch_kwargs = {"headless": False, "timeout": 30000}

# 之后（使用系统 Chrome，零下载）
launch_kwargs = {"headless": False, "channel": "chrome", "timeout": 30000}

# 注意：headless=True 时不能使用 channel='chrome'
# 登录用 headless=False（二维码扫码），非登录操作用 headless=True
```

验证代码：
```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome', headless=True)
    print('System Chrome OK:', browser.version)  # 如 148.0.7778.179
    browser.close()
```

---

## 已知问题

- **headless + channel='chrome' 兼容**：Playwright 1.60.0 支持 `channel='chrome'` 的 headless 模式
- **系统 Chrome 版本**：需要 Chrome 125+（Playwright 1.48+ 的要求），当前系统 Chrome 148 ✅
- **持久化上下文支持**：`launch_persistent_context` 配合 `channel='chrome'` 完全正常
- **user_data_dir**：session/cookie 自动持久化到 `sessions/browser-profile/`

---

## 如果遇到 Chromium 下载卡死

Playwright 的 `__dirlock` 锁文件机制非常脆弱：

1. 下载过程中中断 → 锁文件残留 → 下次运行报 `An active lockfile is found`
2. 手动删锁再重下 → 下载到中途检测到锁被篡改 → 报 `onCompromised` 错误
3. 多次重试后 chromium-1223 目录内文件被 Windows 进程锁住 → `rm -rf` 失败

**正确做法**：压根不走下载路线，直接用 `channel='chrome'`。
