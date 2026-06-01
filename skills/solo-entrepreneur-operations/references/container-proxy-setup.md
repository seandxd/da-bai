# 容器网络代理配置备忘（Clash Verge + host.docker.internal）

> 环境：Hermes Agent 运行在 desktop-containerd 容器内，谷主通过 Windows 主机上的 Clash Verge 翻墙
> 节点：韩国春川，BV机场，¥61/月，61ms延迟，340Mbps下载
> 端口：混合端口 7897（非默认7890）
> 首次配置日期：2026-05-11

## 网络拓扑

```
Windows宿主机
  ├─ Clash Verge (端口7897, 已开Allow LAN)
  │   模式: 规则(Rule) | IPv6: 关
  │   节点: 韩国春川 (BV机场 ¥61/月)
  │
  └─ Desktop Containerd (容器运行时)
       └─ Hermes Agent 容器
            代理: host.docker.internal:7897
            ~/.bashrc 已写入环境变量（持久化）
```

## 关键路径

### 容器内访问主机代理
容器内用 `host.docker.internal:7897`，不是 localhost，不是 127.0.0.1，不是 WSL 网关 IP。

### 防火墙
Windows 侧已添加规则 `New-NetFirewallRule -DisplayName "Clash WSL"` 允许入站到 7897 端口。

## 验证命令

```bash
curl -s -o /dev/null -w "GitHub: %{http_code} (%{time_total}s)\n" --connect-timeout 5 https://github.com
curl -s -o /dev/null -w "Google: %{http_code} (%{time_total}s)\n" --connect-timeout 5 https://www.google.com
```

## 需要重启后才能用的场景

- 如果 Clash Verge 重启或电脑重启后没开 Clash → 容器外网不通
- 谷主需要每次开机先打开 Clash Verge

## 记忆条目（已存）

```
Clash Verge(7897)+韩春川¥61/月.防火墙已开.fq已配~/.bashrc.外网正常走
```
