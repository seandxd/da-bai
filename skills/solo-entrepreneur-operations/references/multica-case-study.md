# Multica 案例研究 — 开源多Agent协作平台

> 研究日期：2026-05-09
> 项目：multica-ai/multica (GitHub 26.6k⭐)

## 核心事实

| 维度 | 数据 |
|:----|:----|
| GitHub | multica-ai/multica |
| Stars | 26.6k (2026-05-09) |
| Forks | 3.2k |
| Commits | 2,901 |
| 创建 | 2026-01-13（4个月） |
| 团队规模 | 4个工程师 + ~20个AI agent（自称"差不多20人团队"） |

## 它是什么

**开源多Agent任务协作平台**——人类和AI智能体在同一个工作区里共同工作。

你可以像给同事派活一样，把任务分配给AI智能体，由它去执行、汇报、在评论里回复。

## 架构：三层分布式

```
Multica Server（云端/自部署）
  管数据：工作区/issue/任务队列
  ❌ 不执行任何AI任务
        ↕ WebSocket
守护进程 Daemon（跑在用户机器上）
  每3秒领任务、每15秒心跳
  调用本地AI工具执行
        ↕
AI 编程工具（11款支持）
  Claude Code / Codex / Cursor / Copilot
  Gemini / Hermes ✅ / Kimi / OpenCode
  OpenClaw / Kiro CLI / Pi
```

**关键设计**：你的API密钥、代码、数据都在本地——Multica服务器一个都看不到。

## 4种触发方式

| 方式 | 场景 |
|:----|:-----|
| 分配issue | 最常见，像给同事派活 |
| 在评论里@智能体 | "这条帮我看一下" |
| 直接对话 | 聊天窗口让它做事 |
| Autopilots | 自动化触发 |

## 对一人公司的启发

### 1. "4人+AI = 20人团队"模式已验证
Multica团队4个工程师+十几个Agent，自称"差不多20人的团队"。这验证了白泽造物「一人公司+数字员工」的模式是行业趋势，不是孤立想法。

### 2. 原生支持Hermes
Multica支持11种AI工具，Hermes位列其中。理论上白泽可直接用Multica编排Agent团队，它已经提供了完整的管理界面（Web UI + 工作区 + 任务分配 + 实时协作）。

### 3. Skills复用
Multica也有"Skills"体系——可复用的agent技能，与白泽的skill体系设计思想一致。两者可互相借鉴。

### 4. 三种使用方式
- Multica Cloud：5分钟上手
- 自部署：Docker Compose
- 桌面应用：原生多标签窗口

## 与白泽Agent操作系统的对比

| Multica | 白泽Agent OS |
|---------|-------------|
| 工作区 + issue | 大白 + 侦察兵/内容工兵协作 |
| 守护进程领任务 | cron调度 + delegate_task |
| 11种AI工具 | Hermes + DeepSeek API |
| Skills体系 | 白泽skill体系 |
| 面向软件开发团队 | 面向文化IP运营 |

## 潜在合作方向

| 方向 | 做什么 | 难度 |
|:----|:------|:----:|
| 🔍 研究代码 | 看Multica的Skills定义方式，借鉴到白泽skill | 低 |
| 🧪 试装 | Docker自部署实例，看能否接Hermes（需检查Docker环境） | 中 |
| 💡 架构学习 | "本地执行+云端管理"设计模式可借鉴到白泽数字员工 | 低 |
| 📝 内容素材 | 《4个人的团队用AI做到了20个人的事》→ 白泽品牌内容 | 低 |

## 参考链接
- GitHub: https://github.com/multica-ai/multica
- 官方文档(中文): https://multica.ai/docs/zh
- 知乎分析: https://zhuanlan.zhihu.com/p/2035375086488777036
