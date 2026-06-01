# Cron投递配置 · 常见问题

> 创建日期：2026-05-15
> 问题：每日热点监测cron生成报告正常，但未投递到飞书对话

## 问题

cronjob配置了 `deliver: origin`，期望投递到创建cron的飞书对话。但实际运行后，报告存到了本地文件，未出现在飞书DM中。

## 原因

Windows环境下的Hermes cron以Scheduled Task运行，没有当前的飞书聊天上下文。`deliver: origin` 指向的是「创建时的来源」，但cron在无人值守模式下，这个来源可能为空或不可达。

## 正确配置

新版cronjob应显式指定投递目标：

```yaml
deliver: feishu:oc_3712a3837d28ba89407cf61a3cbccdca
```

## 验证方法

1. 更新后，检查 `cronjob list` 确认 `deliver` 字段正确
2. 可以执行一次手动测试：`cronjob action=test name=白泽每日热点监测` 检查是否投递成功
3. 等待下一次cron执行，确认自动投递

## 检查清单

- [ ] cronjob的 `deliver` 字段不是 `origin`（在Windows/无人值守环境下）
- [ ] 飞书DM的chat_id是否正确（可通过 `send_message action=list` 获取）
- [ ] 测试运行的输出能正常到达飞书
