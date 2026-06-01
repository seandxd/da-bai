# AnimaHub 架构与课程对比分析（2026-05-08）

> AnimaHub (github.com/15673312611/AnimaHub) ⭐44 — AI漫剧/动漫/动态漫/短剧生成系统
> 前端: Next.js 16 + React 19 + TypeScript | 后端: Spring Boot 3.2 + MySQL 8 | 部署: Docker/宝塔

## 剧本工坊全流程（6阶段）

```
小说/构思 → 大纲(分批) → 单集剧本 → 分镜草稿 → AI出图/视频 → 导入正式制片
```

### 核心设计模式

| 模式 | 具体实现 | 可借鉴到 | 借鉴难度 |
|------|---------|---------|:--------:|
| 分批生成+上下文防重复 | >15集时分批(≤15集/批)，每批传前10条已有大纲给AI+「勿重复」指令 | Agent提案页（已有） | ✅ 已实现 |
| JSON容错+自动重试 | tryRepairJson修复缺逗号/未转义换行/尾随逗号，重试2次 | 提案引擎/视频管线 | 低 |
| 模板分离 | 系统模板+用户模板按场景分类（大纲/剧本/小说压缩），后台管理 | 训练营课程设计 | 低 |
| 草稿→提交 | 分镜草稿存localStorage→确认后导入正式DB→生成workflow | 漫剧训练营流程 | 中 |
| 章节检测+分组改编 | 自动检测"第X章"等模式→用户手动分组→逐组AI压缩→分批生成 | 小说改编训练营 | 低 |

### API端点（后端不公开但路由可推断）

```
POST /script-workshop/generate-outline             → 分批生成大纲
POST /script-workshop/generate-episode-script       → 单集剧本生成
POST /script-workshop/novel-adapt-episode           → 小说改编
POST /ai-agent/shots/{id}/advanced-generate         → 逐镜头AI生成
POST /ai-agent/workflows/{id}/batch-generate-images  → 批量AI生成
```

### 商业化模式

积分+订阅双轨制：用户充值虚拟币 → 按模型消耗 → 月卡/季卡/年卡套餐。
已对接YiZF支付平台，有独立管理后台（Vue3+ElementPlus）管理用户/模型/定价/提示词模板。

### 与白泽训练营对比

AnimaHub定位是「AI自动出片」，白泽训练营定位是「教会人创作」。互补非竞争：
- 学员可以用AnimaHub类的工具快速实验剧本→视频流程
- 训练营教的是底层创作思维（编剧/美术/导演三思维），工具替代不了
- 未来可以合作：学员写出剧本后用AnimaHub自动出参考片，再人工调整
