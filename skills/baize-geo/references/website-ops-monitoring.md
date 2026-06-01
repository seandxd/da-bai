# 白泽网站运维监测

## 架构

```
cron (08:00 UTC+8, 每日)
  → agent mode（带terminal工具集）
    → SSH root@47.93.89.1（使用 ~/.ssh/id_hermes 免密）
      → /usr/local/bin/baize-web-monitor.sh（监测脚本）
    → 分析结果
    → 交付到飞书（正常一句话，异常详细报告）
```

## 监测脚本 `/usr/local/bin/baize-web-monitor.sh`

### 检查项
1. **站点存活** — `curl -sI https://bz.yuxiuai.cn` → 检查 HTTP 200/301/302
2. **SSL证书到期** — `openssl s_client -connect` → 到期前7天预警
3. **磁盘使用率** — `df /` → 超过80%告警
4. **可用内存** — `free -m` → 低于200MB告警
5. **Nginx配置** — `nginx -t` → 配置异常告警

### 设计原则
- **静默模式** — 一切正常时无输出，不浪费用户注意力
- **只有异常才报** — 输出带 ❌ 或 ⚠️ 前缀，一目了然
- **可扩展** — 新增检查项只需在脚本末尾追加

## cron job 配置

```yaml
name: 白泽网站运维监测
schedule: "0 8 * * *"  # 北京时间08:00
deliver: origin         # 交付到当前会话/Gateway
enabled_toolsets: [terminal]
```
