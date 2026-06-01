---
name: trend-radar
description: "白泽趋势雷达系统。需要查看每日热点趋势、跨源热点聚合、为内容选题提供数据支撑时加载。Phase 1: 脚本级0Token采集; Phase 2: Agent级趋势分析; Phase 3: 流水线闭环。"
trigger: "趋势雷达、热点、日报、趋势分析、话题监控、跨源聚合、选题数据"
version: 1.1.0
author: Baize-ZaoWu
license: MIT
metadata.hermes:
  tags: [trend, monitoring, research]
  category: baize
  priority: high
  triggers: [趋势雷达, 热点, 日报, 趋势分析, 话题监控, 跨源聚合, 选题数据]
---

# 白泽趋势雷达

## 架构总览

```
Phase 1（✅ 已上线）           Phase 2（下一阶段）         Phase 3（未来）
┌─────────────────┐         ┌─────────────────┐       ┌─────────────────┐
│ 脚本级聚合       │  →     │ Agent级趋势分析   │  →   │ 流水线闭环       │
│ 0 Token 成本     │         │ 带判断的选题推荐   │       │ 全自动驱动生产    │
│ 每日08:00推送    │         │ 对白泽的适配评分   │       │ 选题→写稿→发布   │
└─────────────────┘         └─────────────────┘       └─────────────────┘
```

## 当前数据源（Phase 2 — CloakBrowser 驱动）

| 数据源 | 采集方式 | 状态 | 数据质量 |
|--------|---------|:----:|---------|
| 百度热搜 | CloakBrowser 渲染提取 | ✅ | 15条，含完整标题 |
| B站热门 | CloakBrowser 渲染提取 | ✅ | 10条，含播放量 |
| 36氪快讯 | CloakBrowser 渲染提取 | ✅ | 8-10条优质商业素材 |
| 知乎热榜 | 🚧 待打通 | 待办 | — |
| 微博热搜 | 🚧 待打通 | 待办 | — |

### 采集引擎变更

**Phase 1 → Phase 2 的核心升级**：用 [CloakBrowser](https://github.com/CloakHQ/CloakBrowser) 替代 urllib/JSON API 采集。

| 维度 | Phase 1 (旧) | Phase 2 (新) |
|------|-------------|-------------|
| 引擎 | `urllib.request` JSON/HTML | CloakBrowser (Chromium 146) |
| 反爬能力 | 无（API封锁即挂） | C++源码级反反爬（reCAPTCHA v3 0.9分） |
| 数据源 | 3个（头条频挂） | 3个（全部稳定） |
| 受限源 | 头条/36氪 | 无（36氪新增成功） |
| 浏览器二进制 | 无 | ~200MB（首次自动下载，后缓存） |

### CloakBrowser 依赖

- **安装**: `pip install cloakbrowser`（系统Python 3.11）
- **路径**: `/c/Users/seanjob/AppData/Local/Programs/Python/Python311/python.exe`
- **首次运行**：自动下载 ~200MB Chromium 146 二进制（耗时约30-60秒，首次cron任务可能因超时挂掉——手动跑一次让下载完成即可）
- **API**: 完全兼容 Playwright Sync API，`from cloakbrowser import launch`
- **Humanize**: `launch(humanize=True)` 启用贝塞尔曲线鼠标/随机打字延迟
- **核验**: `navigator.webdriver = False`, `navigator.plugins.length = 5`, UA 无 HeadlessChrome

### 采集常见坑及修复

#### B站热门采集（最容易出问题）

B站页面结构会不定期改版。如果发现采集结果只有"游戏中心"、"下载客户端"等导航栏内容，说明 CSS 选择器失效了。

**修复步骤**：
1. 打开 `https://www.bilibili.com/v/popular/rank/all`（或直接用 CloakBrowser 加载）
2. 检查 `a[title]` 选择器是否返回真实视频标题（优先用这个，最稳定）
3. 备选：`.rank-item .title` 也能用，但可能混入无关内容
4. 更新脚本中的选择器顺序和排除列表

**当前有效的选择器（2026.5.17 验证）**：
```python
page.wait_for_timeout(3000)  # 多等一会儿确保JS渲染完成
items = extract_texts(page, [
    'a[title]', '.rank-item .title',  # 一个不行就换另一个
])
```

**排除列表**（导航/登录/通用词）：
```python
EXCLUDE = ['登录', '注册', '游戏中心', '下载客户端', '直播', '推荐',
           '热门', '全站', '排行榜', '首页', '动态', '我的']
```

#### 首次运行超时

**现象**：no_agent 模式下第一次 cron 执行静默失败（空输出或 exit code 1），第二次以后正常。

**原因**：CloakBrowser 首次运行需要下载 200MB Chromium 二进制，在 cron 的 30 秒超时窗口内无法完成。

**修复**：手动跑一次让 Chromium 下载完成，后续 cron 自动正常：
```bash
/c/Users/seanjob/AppData/Local/Programs/Python/Python311/python.exe /c/Users/seanjob/AppData/Local/hermes/scripts/trend_radar.py
```

#### Cron脚本退出码127（bash未找到）

**现象**：no_agent cron job 的 `.sh` 脚本失败，exit code 127，但手动执行正常。

**原因**：cron调度器执行 `.sh`/`.bash` 脚本时调用 `bash <script>`。Windows上git-bash可能不在cron子进程的PATH中，导致bash找不到（exit 127=command not found）。

**修复**：用 `.py` 包装器代替 `.sh` 包装器。Python文件由cron通过Hermes venv Python执行（始终可用）。包装器用 `os.path.join(LOCALAPPDATA, ...)` 构造Windows原生路径，通过 `subprocess.run` 调用系统Python 3.11：

```python
# run_trend_radar.py — cron兼容的Python包装器
import subprocess, sys, os

python_path = os.path.join(
    os.environ.get("LOCALAPPDATA", "C:\\Users\\seanjob\\AppData\\Local"),
    "Programs", "Python", "Python311", "python.exe"
)
target = os.path.join(
    os.environ.get("LOCALAPPDATA", "C:\\Users\\seanjob\\AppData\\Local"),
    "hermes", "scripts", "trend_radar.py"
)
result = subprocess.run([python_path, target],
    capture_output=True, text=True, timeout=120,
    creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
if result.stdout: print(result.stdout)
if result.stderr: print(result.stderr, file=sys.stderr)
sys.exit(result.returncode)
```

#### Python 环境不匹配

**现象**：`No module named 'cloakbrowser'` 报错，但 `pip list` 显示 cloakbrowser 已安装。

**原因**：系统中有多个 Python 版本（Hermes venv Python、系统 Python 3.11、Mingw Python）。cloakbrowser 安装在一个 Python 下，但 trend_radar.py 被另一个 Python 执行。

**诊断方法**：
```bash
# 检查 trend_radar.py 实际由哪个 Python 运行
head -1 trend_radar.py  # 看 shebang

# 验证哪个 Python 有 cloakbrowser
python3 -c "import cloakbrowser; print('OK')" 2>&1
# vs
/c/Users/seanjob/AppData/Local/Programs/Python/Python311/python.exe -c "import cloakbrowser; print('OK')" 2>&1

# 确认安装位置
pip list | grep -i cloak
pip3 list | grep -i cloak
```

**修复**：通过 `run_trend_radar.py` 包装器（已在cron中配置）指定系统 Python 3.11 的完整路径，subprocess调用确保使用正确的Python。如果包装器失效，手动验证：
```bash
# 确认哪个Python安装了cloakbrowser
/c/Users/seanjob/AppData/Local/Programs/Python/Python311/python.exe -c "import cloakbrowser; print('OK')"

# 在系统Python 3.11下安装
/c/Users/seanjob/AppData/Local/Programs/Python/Python311/python.exe -m pip install cloakbrowser
```

**已验证**：安装后 `pip list` 显示 `cloakbrowser 0.3.28`，但 Hermes venv Python 不共享此安装。包装器脚本必须指向安装了 cloakbrowser 的那个 Python。

## 脚本文件

位置: `~/AppData/Local/hermes/scripts/trend_radar.py`（v2.0）

**v2.0 升级内容（2026-05-30）：**
- **缓存机制** — 保存最近7天趋势数据至 `~/.hermes/cache/trend_radar/`
- **变化检测** — 与昨日对比，无变化则输出 [SILENT]
- **格式路由** — 按数据源类型（社会热榜/深度内容）输出不同格式
- **变化摘要** — 今日新增/消失/持续的趋势，供Agent分析层消费
- **结构化摘要** — 输出 `latest_summary.json`，供其他模块读取

执行方式：
- 通过 `run_trend_radar.py` Python包装器调用（解决bash不在cron PATH的问题）
- 包装器位置：`~/AppData/Local/hermes/scripts/run_trend_radar.py`

输出文件：
- `~/.hermes/cache/trend_radar/radar_{date}.json` — 完整数据（保留7天）
- `~/.hermes/cache/trend_radar/latest_summary.json` — 结构化摘要

### 变化检测输出格式

latest_summary.json：
```json
{
  "date": "2026-05-30",
  "changed": true,
  "total_items": 33,
  "categories": {"AI/科技": 4},
  "diff": {"added": ["新标题"], "gone": ["旧标题"], "kept": ["持续标题"]},
  "cross_source": ["跨源热词"]
}
```

### 与系统协作

趋势雷达 → latest_summary.json → 每日热点监测（Agent）→ 检查changed字段
- changed=false → [SILENT]，跳过分析
- changed=true → 只分析diff.added的新增内容
   /c/Users/seanjob/AppData/Local/Programs/Python/Python311/python.exe /c/Users/seanjob/AppData/Local/hermes/scripts/trend_radar.py
   ```

2. **cron自动调度** — 通过 `run_trend_radar.py` Python包装器：
   - 包装器位置：`~/AppData/Local/hermes/scripts/run_trend_radar.py`
   - 包装器作用：解决cron上下文找不到bash的问题（exit 127）
   - 包装器用Hermes venv Python执行，内部subprocess调用系统Python 3.11

## Cron 配置

```yaml
name: 白泽趋势雷达日报
script: run_trend_radar.py    # Python包装器（替代旧.sh，解决exit 127问题）
schedule: "0 8 * * *"         # 北京时间 08:00（UTC 00:00）
no_agent: true                 # 0 Token 模式，脚本 stdout = 推送内容
deliver: origin
```

⚠️ cron在Windows上执行 `.sh`/`.bash` 脚本时可能因找不到bash而失败（exit code 127）。解决方案：用 `.py` 包装器调用目标Python二进制（见上方「Cron脚本退出码127」章节）。

注：新脚本无需手动 run，系统自动在 08:00 北京时间触发。

## 与现有系统的关系

趋势雷达与现有 `每日热点监测 cron (content-automation-pipeline)` **协同互补**：

| 任务 | 模式 | Token消耗 | 产出内容 |
|------|------|:---------:|---------|
| 白泽趋势雷达 | `no_agent` 脚本 | **0** 🎯 | 全平台热点原始数据（今日大家都在关注什么） |
| 每日热点监测 | LLM Agent | 中 | 6类文化信号分析+白泽适配判断（这些热点对白泽意味着什么） |

趋势雷达提供「原料」，热点监测做「加工」。

## 待办（Phase 1.5 — 已上线）

- [x] 新增36氪快讯源（CloakBrowser 渲染提取）
- [x] 从urllib升级到CloakBrowser引擎（告别反爬封锁）
- [x] 修正cron调度时间（08:00北京时间）
- [ ] 优化跨源热点分析词库（白泽关心的领域词汇）
- [ ] 将今日趋势数据同步写入素材池（供选题用）
- [ ] 增加与 `每日热点监测` cron 的联动：趋势雷达脚本输出注入到热点监测的 prompt 上下文中

## 待办（Phase 2 — Agent趋势分析）

- [ ] 新增带"白泽适配度评分"的趋势分析层
- [ ] 今日热点 → 哪些和白泽4大业务线相关 → 自动选题推荐
- [ ] 推送改为：趋势雷达日报 + 大白分析简报 两份

## 依赖

- Python 3.11（系统路径：`/c/Users/seanjob/AppData/Local/Programs/Python/Python311/python.exe`）
- CloakBrowser（`pip install cloakbrowser`，Chromium 146 约200MB）
- 无需第三方API Key
- 数据源均为反爬绕过后的自由可访问内容


---

## 失败模式与兜底树

| 失败现象 | 触发条件 | 一线修复 | 仍失败兜底 |
|:---------|:---------|:---------|:----------|
| 热点采集返回空 | 反爬/API限流/网站改版 | 切换数据源（Bing→Baidu→Sogou） | 标注「数据采集受限」，用已有数据做趋势判断 |
| 跨源热点聚合时间差 | 不同平台同一热点发布时间差>6小时 | 以最早发布源的时间为准 | 标注「可能存在时效差」 |

## 反例黑名单

| 行为 | 为什么不行 | 替代做法 |
|:-----|:----------|:---------|
| ❌ 凭记忆报热点 | 热点数据有时间敏感性 | 必须先跑采集脚本再回答 |
