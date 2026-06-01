# 记忆管理系统实施细节

> 本文件记录在 X1C WSL 环境中实际部署的记忆管理系统状态。
> 设计方法论参见 SKILL.md 中的「智能体记忆管理规范」章节。

## 目录结构

```
/opt/data/daily-records/
├── YYYY-MM-DD.md          ← 每日完整记录（大白手动维护）
├── archive/               ← （未启用，归档直接放同级）
└── auto_archive.py        ← 午夜归档辅助脚本（副本在 ~/.hermes/scripts/）
```

## 每日记录文件格式

```markdown
# 2026-05-01 工作记录

## Q1-客户与业务
- 客户线索、合作、产品

## Q2-项目与任务
- 待办、Deadline

## Q3-方法与洞察
- 方法论、心得

## Q4-环境与配置
- 工具版本、部署状态

## 今日决策摘要
1. ...
```

## Cronjob 配置

- **名称**: 每日记忆归档与清理
- **调度**: `0 0 * * *`（每日 00:00 UTC）
- **脚本**: `~/.hermes/scripts/auto_archive.py`
- **提示**: 严格按脚本输出的指令执行归档+清理
- **状态**: ✅ 已激活

## 归档流程（已修复：2026-05-01）

`auto_archive.py` 运行，输出今天/昨天的日期标签和4条优先级规则：

```
规则1（最高优先级）：带 [PERSIST] 的条目 → 永不删除
规则2：以 DELETE_TAG| 开头且无 [PERSIST] → 归档后删除
规则3：以 KEEP_TAG| 开头 → 保留
规则4：其他 → 保留
```

Cronjob agent 按规则逐条检查 MEMORY.md，严格按优先级执行：

1. 读取 `/opt/data/memories/MEMORY.md`
2. 逐条检查：有 [PERSIST] → 跳过，不进入任何删除候选
3. 以 DELETE_TAG 开头且无 PERSIST → 写入归档文件后，用 `memory(action='remove', old_text=...)` 删除
4. 再次确认所有 [PERSIST] 条目都保留

### 归档流程（旧版，已废弃）

> 旧版指令存在逻辑冲突：同时要求「删 DELETE_TAG 条目」和「保留 [PERSIST] 条目」，
> 当所有条目同时满足两个条件时（全部同一日期），AI 无法执行 → 什么都不做。
> 2026-05-01 修复为明确的4条优先级规则。

## 注意事项

- 系统日期影响标签：实际 tag = `date +%y%m%d`（如 260501）
- 记忆条目以 `memory(action='add')` 创建，每条 `add` 创建一个独立条目
- `memory(action='replace')` 替换的是**整个条目内容**，不是追加
- 删除用 `memory(action='remove', old_text='匹配子串')` 匹配条目内容
- Cronjob 只清理带日期前缀的条目；无前缀旧条目需手动清理
- 日期前缀需和系统 date 一致，否则 cronjob 不会匹配
