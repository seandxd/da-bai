# 自动化存草稿路径避坑记录

> 2026-05-26 首次验证 | 场景：谷主要求自动化存草稿

---

## 一句话教训

**自动化存草稿在非交互终端中，Chrome窗口在用户桌面不可见，导致扫码登录失败。不要作为默认路径。**

---

## 实际操作记录

### 尝试路径

```
谷主要求 → 自动化存草稿（cli.py publish --no-publish）
           ↓
① cli.py status → "✅ Cookie未过期"（实际已过期）
           ↓
② cli.py publish → Chrome启动但窗口不可见
           ↓
③ 用户说"没有看见哦"
           ↓
④ 转小琢人工 → 发送MD+封面给谷主
```

### 三大坑点

#### 坑1：`cli.py status` 不可靠

```
$VENV cli.py status
🔵 微信公众平台: 有保存的会话（14 个cookie）
   ✅ Cookie未过期
```

但实际打开登录页时仍然需要扫码。Cookie 文件存在但已过期——检查器只检查文件是否存在/格式是否合法，不验证实际有效性。

**对策**：不要依赖 `cli.py status` 的结果。如果距离上次登录超过24小时，直接假设需要重新扫码。

#### 坑2：Chrome 在用户桌面可能不可见

Playwright 使用 `launch_persistent_context` 启动 Chrome，配置了 `headless=False`。在 git-bash 终端运行时：

1. Chrome 进程会在后台启动（通过 `powershell Get-Process -Name chrome` 可看到）
2. 但由于进程在非交互终端中启动，Chrome 窗口可能被最小化、隐藏在后台、或者根本没显示在用户屏幕上
3. 用户无法找到 Chrome 窗口来扫码

**对策**：
- 先确认用户是否能看到 Chrome 窗口，问一句"桌面上有没有弹出 Chrome 窗口？"
- 如果用户说"没有"或"看不见"——立即转小琢路径，不继续排查
- 不要尝试用 `--remote-debugging-port` 切换方式——在用户看不见 Chrome 的情况下，技术手段挽救不了交互问题

#### 坑3：背景进程的 stdout 不可见

```
process(background=true, command="cli.py login")
→ process(log) 返回空输出
→ process(wait) 超时
→ Chrome 实际已启动但无任何可见输出
```

`cli.py login` 的 `print()` 输出（比如"等待扫码...""还在等扫码...（剩余XX秒）"）在背景进程中不可见，除非用 `notify_on_complete` 或写日志文件。

**对策**：
- 自动化路径必须在 **foreground terminal** 中运行（`timeout=180`）
- 使用 `export PYTHONUNBUFFERED=1` 确保输出即时刷新
- 或重定向 stdout 到日志文件：`$VENV cli.py login > draft_log.txt 2>&1`

---

## 决策规则

```
用户说"帮我存到公众号草稿箱"
  │
  ├─→ 先问：走自动化还是给小琢？
  │
  ├→ 用户选自动化（备选路径）：
  │   ① 确认用户可以看见桌面 Chrome 窗口
  │   ② 运行 cli.py publish --no-publish（foreground，timeout=180）
  │   ③ 如果用户说没看到 Chrome → 立即停，转小琢
  │   ④ 如果扫码成功 → 通知谷主去草稿箱预览
  │
  └→ 用户选小琢/默认（主路径）：
      直接发 MD+封面+标题/摘要给谷主转小琢
```
