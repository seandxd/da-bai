# MemGPT (Letta) 调研记录

> 调研日期：2026-05-15 | 评级：🟡 Yellow — 可用但有坑

## 项目概况

- **GitHub**: [letta-ai/letta](https://github.com/letta-ai/letta) ⭐22.7k
- **许可证**: Apache 2.0 ✅ 可商用
- **维护状态**: 活跃（每日有commit）
- **本质**: 一个有长期记忆能力的Agent框架

## 风险评估

| 维度 | 评级 | 说明 |
|:----|:----:|:-----|
| 项目健康度 | 🟢 优秀 | 22.7k⭐，活跃维护 |
| 安全风险 | 🟢 低 | 可完全本地运行，数据不出机器 |
| 集成成本 | 🟡 中 | 必须跑`letta server`后台进程 |
| 运行成本 | 🟡 中 | +150~300MB常驻内存 |
| 白泽适配度 | 🟢 增量价值明显 | 但自建方案可替代80%功能 |

## 与自建方案对比

| 能力 | Letta | 自建memory_extract.py |
|:----|:----:|:--------------------:|
| 自动提取 | ✅ | ✅ |
| 更新/替换 | ✅ | ✅ |
| 分层记忆 | ✅ | ❌ (Phase 2) |
| 实时注入 | ✅ | ❌ (Phase 2) |
| 关系图谱 | ✅ | ❌ (Phase 3) |
| 零额外服务 | ❌ 需跑服务 | ✅ |
| 无架构冲突 | ❌ agent冲突风险 | ✅ |

## 最终决策

**不接入Letta，改自建记忆萃取引擎。** 原因：
1. Letta的agent框架与Hermes存在冲突风险
2. 白泽真正缺的是「自动提取+去重更新」——Letta80%的功能用不上
3. 自建方案用20%的工作量解决了80%的问题，0安全风险

## 如果以后需要

接入方向：仅用Letta作为memory provider（通过SDK的`create_agent` + `send_message`，bypass其agent loop）。Hermes每个session对应一个Letta agent。
