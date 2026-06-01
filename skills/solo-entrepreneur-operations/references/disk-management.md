# Docker/WSL 磁盘空间诊断与管理

> 一人公司容器环境磁盘占用的排查方法论
> 适用场景：用户反映C盘空间不足 / 容器看起来很大 / "感觉要被撑爆了"

## 容器内部空间排查

### 第一步：看总体

```bash
df -h /                    # 容器总占用
docker system df           # Docker 磁盘占用（如果docker daemon可用）
docker images              # 镜像大小
docker ps -s               # 容器大小（含可写层）
```

### 第二步：找大块头

容器内典型的大块头目录（排序参考）：

| 目录 | 常见大小 | 说明 |
|------|:--------:|------|
| `/opt/hermes` | ~1.9G | Hermes Agent 本体 |
| `node_modules`（如有）| ~300-500MB | 如果装过npm/pnpm项目 |
| `.agent-browser` | ~374MB | Chrome浏览器（爬虫用）|
| `.cache` + `.local` + `.npm` | ~200MB+ | pip/node缓存 |
| `sessions/` | ~64MB | 对话记录（随时间增长）|
| `bin/` | ~89MB | 工具（deepseek-tui等）|

### 第三步：排查技巧

当 `du -sh` 超时时（目录文件太多）：

```bash
# 1. 先查inode（看是不是太多小文件）
df -i /

# 2. 用文件名代替大小排查
ls -la /opt/data/sessions/ | wc -l    # 文件数量

# 3. 用 find 找大文件
find /opt -maxdepth 4 -type f -size +50M 2>/dev/null

# 4. 挨个查已知目录
ls -d /opt/data/*/                 # 列所有子目录
for d in sessions workspace sandboxes scraping-tools logs; do
    echo "$d: $(ls /opt/data/$d/ 2>/dev/null | wc -l) files"
done
```

## C盘空间：真正的元凶不是容器本身

当用户抱怨"C盘要撑爆了"时，占空间的不是容器里的11G，而是三样东西：

| 项目 | 估算大小 | 位置 |
|------|:--------:|------|
| 🐳 Docker镜像 | ~5-8GB | `C:\Users\<用户>\AppData\Local\Docker` |
| 🪟 WSL虚拟硬盘（ext4.vhdx） | ~15-25GB | `C:\Users\<用户>\AppData\Local\Packages\*WSL*` |
| 📦 容器本身 | ~11GB | 藏在WSL的vhdx里 |

**注意**：WSL的VHDX文件"扩容不缩水"——你删了容器内的文件，VHDX不会自动回收空间。需要手动压缩。

## 可执行的清理操作

### 安全级（无副作用）

```bash
# 清理pip缓存
rm -rf ~/.cache/pip

# 清理pnpm缓存
rm -rf ~/.cache/pnpm

# 清理sessions旧记录（保留最近30条）
find /opt/data/sessions -type f | sort | head -n -30 | xargs rm

# 清理Docker构建缓存（不影响运行中的容器）
docker builder prune -f
```

### 中等级（需重建，但可自动化）

```bash
# 清理node_modules（下次用时pnpm install）
rm -rf /opt/data/home/hermes-workspace/node_modules

# 清理npm缓存
rm -rf ~/.npm
```

### 高级操作（需Windows侧执行）

**压缩WSL虚拟硬盘**：
```powershell
# Windows PowerShell （管理员）
wsl --shutdown
diskpart
# 在diskpart中：
select vdisk file="C:\Users\<用户名>\AppData\Local\Packages\<WSL包名>\LocalState\ext4.vhdx"
attach vdisk readonly
compact vdisk
detach vdisk
exit
```

**迁移Docker镜像到D盘**：
```powershell
# Docker Desktop → Settings → Resources → Advanced
# 修改 Disk image location 到 D:\Docker
```

## 建议的监控策略

- 定期检查：`df -h /` 监控容器内占用
- 关注 sessions 目录大小——对话记录是唯一持续增长的本地数据
- 如果hermes-workspace装了node_modules但不再使用，主动清理
