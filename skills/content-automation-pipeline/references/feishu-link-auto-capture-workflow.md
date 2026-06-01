# 飞书链接自动归集工作流

> 受 OpenHuman Auto-Fetch 机制启发（2026-05-18）
> 当谷主在飞书分享链接时，自动抓取内容并归集到白泽知识库

## 脚本位置

`~/AppData/Local/hermes/scripts/feishu-link-auto-capture.py`

## 脚本能力

| 功能 | 说明 |
|:----|:------|
| URL抓取 | 多UA轮询（Googlebot优先→Chrome兜底），支持头条/公众号/知乎/GitHub等 |
| 元数据提取 | 标题/描述/作者/发布时间（JSON-LD + meta标签 + 正则三重兜底） |
| 平台识别 | 自动识别头条/微信公众号/知乎/B站/小红书/36氪/GitHub/YouTube |
| 知识库写入 | 写入 `wiki/raw/articles/{slug}.md`，YAML frontmatter + 元数据 + 内容预览 |
| 索引更新 | 自动追加到 `wiki/index.md` 并更新日期 |
| 防覆盖 | 使用 `open("x")` 模式，同名文件自动加日期后缀 |

## 调用方式

```bash
# 基本用法
python3 feishu-link-auto-capture.py <URL>

# 带上下文（推荐）
python3 feishu-link-auto-capture.py <URL> --context "谷主在飞书分享" --title "自定义标题"
```

## 输出规格

每条链接产生两档素材：

```
原始素材（脚本自动）→ wiki/raw/articles/{slug}.md
├── 标题/描述/作者/平台/时间
├── 内容预览（前3段有效<p>）
└── 大白判断占位（待填写）

结构化分析（人工判断）→ wiki/entities/ 或 wiki/concepts/
└── 白泽视角分析、与现有知识的关系、后续行动建议
```

## 和现有素材源的关系

| 素材源 | 方式 | 频率 | 筛选逻辑 |
|--------|------|:----:|:---------|
| 侦察兵 | 每日cron热点扫描 | 每日 | 6类文化信号关键词匹配 |
| 素材自动识别 | 会话中识别"有料瞬间" | 实时 | 踩坑/发现/方法论/案例 |
| **飞书链接自动归集** | 谷主分享链接时触发 | 实时 | 谷主主动分享→天然高价值 |

## 已知陷阱

1. **Python stdout被吞** — git-bash下Python print中文 → 输出为空（exit code 0）。必须用 `stdout通到文件 → cat读取` 或直接走 `execute_code` 工具
2. **hashlib.md5用法** — `hashlib.md5(text.encode())[:8].hex()` 是错的（不能对hash对象切片）。正确：`hashlib.md5(text.encode()).hexdigest()[:8]`
3. **同名文件防覆盖** — `open(path, "x")` 模式在文件已存在时报FileExistsError，脚本自动降级为加日期后缀

## 产出记录

| 日期 | URL | 归集路径 | 状态 |
|:----|:---|:---------|:----:|
| 2026-05-18 | 头条 OpenHuman分析 | `raw/articles/openhuman.md` | ✅ |
| 2026-05-18 | 头条 Hermes 8个Skill | `raw/articles/auto-capture-6f40d548.md` | ✅ |
