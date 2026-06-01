# Hermes 容器代理设置（Windows Clash Verge + WSL）

> 记录日期：2026-05-11
> 环境：Hermes 运行在 desktop-containerd 容器中，通过 9p 协议挂载 `C:\Users\seanjob\.hermes\` 到 `/opt/data`

## 核心问题
Hermes 容器默认无法访问外网（GitHub 慢、Google 被墙），需要通过 Windows 主机的 Clash Verge 代理转发。

## 关键配置

### 1. Windows 防火墙规则（管理员 PowerShell）
```powershell
New-NetFirewallRule -DisplayName "Clash WSL" -Direction Inbound -Protocol TCP -LocalPort 7897 -Action Allow
```

### 2. 容器内代理环境变量
Clash Verge 混合端口为 7897。容器内通过 `host.docker.internal:7897` 访问。

```bash
export http_proxy=http://host.docker.internal:7897
export https_proxy=http://host.docker.internal:7897
```

### 3. 智能代理切换脚本
位置：`/opt/data/scripts/proxy-switch.sh`
功能：检测 Clash 是否在线（ping port 7897），在线走代理，离线直连。

```bash
#!/bin/bash
CLASH_PORT=7897
PROXY_HOST="host.docker.internal"

if timeout 0.5 bash -c "echo > /dev/tcp/${PROXY_HOST}/${CLASH_PORT}" 2>/dev/null; then
    export http_proxy="http://${PROXY_HOST}:${CLASH_PORT}"
    export https_proxy="http://${PROXY_HOST}:${CLASH_PORT}"
else
    unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY
fi
```

### 4. 永久生效
在 `~/.bashrc` 中添加：
```bash
source /opt/data/scripts/proxy-switch.sh
```

### 已知约束
- Windows 重启后需先打开 Clash Verge，代理才会生效
- 容器用 `host.docker.internal` 而非 `localhost` 或 Windows IP 访问代理
- 目前走韩国春川节点（61ms 延迟，340Mbps 带宽），对 GitHub/Google 完全够用
