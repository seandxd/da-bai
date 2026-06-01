# 2026-05-17 Windows环境热点监测执行实录

> 记录本次会话的完整采集过程，作为Windows环境下的基线参考。
> 所有时间均为北京时间（UTC+8）。

## 执行参数

- 系统：Windows 10, git-bash (MSYS2)
- 时间：2026-05-17 08:00
- 角色：侦察兵cron（无人值守）
- 技能：content-automation-pipeline

## 采集结果汇总

| 数据源 | 状态 | 数据量 | 方式 | 耗时 |
|:-------|:----:|:------:|:----|:----:|
| 36氪 RSS (HTTP) | ✅ | 30条 | curl | ~8s |
| 人民网文化频道 (HTTP) | ✅ | 20+条标题（JS渲染仅文本） | curl | ~5s |
| 百度热搜 (HTTPS) | ✅ | 40条热搜词 | curl | ~5s |
| 头条热榜 (bb-browser) | ✅ | 20条含热度值 | npx bb-browser | ~15s |
| 头条热榜 (curl HTTP) | ✅ | 50条含分类 | curl | ~8s |
| 品橙旅游 | ❌ 不可达 | — | curl HTTP | timeout |
| Google News RSS | ❌ 不可达 | — | curl HTTPS | timeout |
| 微博热搜 | ❌ 已知失效 | — | 跳过 | — |
| 知乎热榜 | ❌ 需登录态 | — | 跳过 | — |

## 工具链行为

### curl 行为
- HTTPS → 36kr.com/feed → 空响应/失败
- HTTP → 36kr.com/feed → 128KB RSS XML, 30条
- HTTP → culture.people.com.cn → 17KB HTML（JS渲染，仅文本标题可提取）
- HTTPS → top.baidu.com → 224KB HTML（成功）
- 头条热榜JSON → 100KB JSON（成功，50条）
- **退出码49** = curl在git-bash下HTTP/HTTPS切换时的常见错误，非网络故障

### Python stdout 编码
- `PYTHONIOENCODING=utf-8` 无法修复
- 含中文字符的print → 静默空输出
- 解决方案：写入文件或使用grep/sed

### bb-browser
- `npx bb-browser site toutiao/hot --json` → 20条JSON，含热度值
- 无需daemon启动（npx自动处理）

## 本次产出

- 信号数量：7条（活跃3 + 储备4）
- 选题推荐：P0×2, P1×1
- 今日关键词：情感驱动 · AI工业化 · 在地表达
