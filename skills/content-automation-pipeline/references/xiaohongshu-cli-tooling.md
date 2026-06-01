# xiaohongshu-cli 安装与认证（Windows）

> **来源**：2026-05-29 会话实测。Hermes 技能中心 skills.sh 找到了 jackwener 系列 CLI。
> **安装标识**：`skills-sh/jackwener/xiaohongshu-cli`
> **命令名**：`xhs`

## 安装

```bash
uv tool install xiaohongshu-cli
# 或 pipx install xiaohongshu-cli
```

验证：`xhs --help` 应显示 search/read/hot/post/like/comment 等子命令。

## 认证（Windows 特有坑）

**问题**：`browser-cookie3` 无法在子进程上下文中读取 Chrome 加密 cookie（Windows DPAPI 权限问题）。

**失败的方法**：
- `xhs login --cookie-source chrome` → `No 'a1' cookie found`
- `xhs login --qrcode` → Camoufox 浏览器崩溃
- `playwright install chromium` → EPERM 权限错误

**成功的方法**：
1. 用户在 Chrome 打开 https://www.xiaohongshu.com/ 并登录
2. 跑 `xhs login` 自动提取 cookie
3. 如果 Chrome 正在运行，先关掉再试（cookie 数据库被锁定）

**终极 fallback**：
如果自动提取都失败，跑 `document.cookie` 手动导 cookie。

## 常用命令

```bash
xhs search <词> --json            # 搜索
xhs hot -c food --yaml            # 热点 (food/travel/love等)
xhs read <url> --json             # 读笔记
xhs comments <url> --all --json   # 评论分析
xhs post --title "" --body ""     # 发布
xhs user <id> --json              # 用户资料
xhs like/favorite/comment         # 互动
```

## 同类工具（jackwener）

| 工具 | 安装 | 功能 |
|------|------|------|
| weibo-cli | `uv tool install weibo-cli` | 微博 |
| boss-cli | skills.sh 可搜 | 招聘 |
| rdt-cli | skills.sh 可搜 | Reddit |

## 与流水线整合

- 竞品调研：`xhs search <品牌>` + `xhs user <id>`
- 热点监测：`xhs hot -c travel` 纳入趋势雷达
- 发布：`xhs post` 替代手动
- 评论分析：`xhs comments <url> --all --json`
