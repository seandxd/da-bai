# Kanban + Profiles 流水线验证记录

> 验证时间：2026-05-07
> 验证场景：谷主去司法局现场考察前，要求升级内容流水线为真·多Agent
> 当前状态：✅ 架构设计完成，待首次实战验证

## 验证结论

### Profiles 状态

| Profile | 目录 | toolsets | 可用性 |
|---------|------|----------|:------:|
| **scout** | `/opt/data/profiles/scout/` | terminal+web+file+cronjob | ✅ 配置完整 |
| **content** | `/opt/data/profiles/content/` | terminal+web+file+skills+cronjob | ✅ 配置完整 |
| **sales** | `/opt/data/profiles/sales/` | terminal+web+file | ✅ 配置完整 |

### 当前调度方式

主实例（大白）= `/opt/data/`（默认 config，`HERMES_PROFILE` 为空）

Kanban 调度命令：
```bash
# 素材采集 → scout
hermes kanban create "素材采集：[标题]" \
  --assignee scout \
  --body "..."

# 写作产出 → content（依赖上一步完成）
hermes kanban create "写作产出：[标题]" \
  --assignee content \
  --parent TASK_ID \
  --body "..."
```

### 已知约束

1. **Profile 名与 Kanban 严格一致** — `--assignee scout` 必须匹配 profile 目录名
2. **依赖链 `--parent`** — 素材采集未完成时写作任务不会启动，这是流水线的核心调度机制
3. **Scout 没有 skills 工具集** — 不能加载技能，只能做原始数据采集
4. **Content 有 skills 工具集** — 可以 load `multi-agent-content-pipeline` 获取写作标准和附录

### 尚未验证

- [ ] scout profile 的 Kanban 任务能否正常启动并执行 web_search
- [ ] `--parent` 依赖链是否自动触发下游任务
- [ ] content profile 能否通过 skills 读取本技能中的写作标准
- [ ] 多个 profile 并发跑会不会有资源冲突（Chrome/网络IO）

## 三位模式下切换

见主 SKILL.md 的「三种工作模式」表。执行时：

| 模式 | 命令数 | 预期耗时 |
|:----:|:------:|:--------:|
| 急速 | 1个 `kanban create` | ~10分钟 |
| 标准 | 2个 `kanban create`（依赖链） | ~30分钟 |
| 深度 | 3个 `kanban create`（依赖链） | ~1小时 |

## 参考

- `kanban-orchestrator` skill：编排模式详解（分解/路由/反诱惑规则）
- `kanban-worker` skill：worker 生命周期（orient → work → heartbeat → complete）
