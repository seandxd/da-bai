# AnimaHub 深度研究报告（完整版，2026-05-08）

## 项目基本信息

| 项目 | 数据 |
|------|------|
| 仓库 | 15673312611/AnimaHub |
| ⭐ | 44 |
| 🍴 | 9 |
| 📅 创建 | 2025-12-12 |
| 📅 最后更新 | 2026-05-02 |
| 📝 License | 未声明 |
| 👤 作者 | 15673312611（微信联系：soe303） |

## 一句话定位

> AI漫剧/动漫/动态漫/短剧生成系统。支持小说导入转剧本，一键实现文本到AI动漫的自动化创作。

在线体验：https://anima.cutb.cn

## 技术架构

### 前端（完整开源）

| 技术 | 版本 |
|------|------|
| Next.js | 16.2.3 |
| React | 19.2.0 |
| TypeScript | 5.9.3 |
| TailwindCSS | 4.1.17 |
| Framer Motion | 12.23.24 |
| STOMP WebSocket | @stomp/stompjs 7.2.1 |
| Axios | 1.15.0 |

### 后端（不开源，仅前端能推断）

Spring Boot 3.2 + MySQL 8，部署时独立运行。

### 部署

```
生产：Docker Compose
备选：宝塔面板 Next.js standalone 模式（server.js端口3105）
```

## 核心目录结构（前端）

```
anima-hub-client/
├── app/                    # Next.js Pages Router页面
│   ├── admin/              # 管理后台（需权限）
│   ├── ai-image/           # AI图像生成页
│   ├── anime-project/      # 动漫项目页
│   ├── assets/             # 素材资产管理
│   ├── characters/         # 角色库
│   ├── create-simple/      # 快速创建
│   ├── dashboard/          # 用户仪表盘
│   ├── login/              # 登录
│   ├── pay-result/         # 支付结果页
│   ├── register/           # 注册
│   ├── script-workshop/    # 剧本工坊（核心模块）
│   ├── scripts/            # 分镜脚本页
│   ├── settings/           # 用户设置
│   ├── test-auth/          # 测试页
│   └── videos/             # 视频管理
├── components/             # 共享组件
│   ├── AuthGuard.tsx
│   ├── ChatDialog.tsx
│   ├── ClientLayout.tsx
│   ├── Navbar.tsx
│   ├── Sidebar.tsx
│   └── ui/                 # Radix UI组件封装
├── lib/                    # 工具库
│   ├── api.ts              # 统一API客户端
│   ├── script-workshop/    # 剧本工坊核心逻辑（类型/提示词/JSON修复/存储）
│   ├── imageApi.ts         # 图像生成API
│   ├── coinApi.ts          # 积分API
│   ├── websocket.ts        # WebSocket客户端
│   └── ...
├── scripts/postbuild.mjs   # 构建后脚本
└── public/                 # 静态资源
```

## 剧本工坊核心模块（lib/script-workshop/）

| 文件 | 功能 | 关键内容 |
|------|------|---------|
| types.ts | 类型定义 | ScriptWorkshopSettings（风格/叙事/平台/集数/时长/镜头参数）、NovelChapter、NovelAdaptationGroup |
| prompt.ts | 提示词模板 | outline/script/novel三段模板，含设置参数上下文块构建、镜头估算、叙事模式标签 |
| json.ts | JSON容错解析 | extractFirstJsonObject、tryRepairJson（8种修复策略：缺逗号/未转义换行/尾随逗号等）、safeJsonParse |
| projects-api.ts | 项目API | 创建/保存/加载/更新项目 |
| storage.ts | 本地存储 | 基于localStorage的项目持久化 |
| retry.ts | 重试逻辑 | retryWithValidation（带验证的重试，最大2次） |
| format.ts | 格式化 | 基础格式化工具 |

## 全流程技术细节

### 阶段0：项目创建

创建时只填标题，其他参数进编辑页再调。参数：
- 风格：动漫短剧 / 真人短剧
- 叙事方式：纯解说 / 半解说 / 纯对话
- 语气/题材：悬疑、反转、甜宠、热血（自由输入）
- 平台：短视频 / YouTube
- 画幅：9:16 / 16:9
- 集数：默认10集（可改）
- 单集时长：默认90秒
- 平均镜头时长：默认3.5秒 → 决定总镜头数

### 阶段1：素材导入（两种模式）

**A. 灵感创作模式**
直接在编辑器粘贴自由构思文字。

**B. 小说改编模式**
```
长篇小说文本 → AI自动识别章节 → 用户手动分组（每组对应一集）→ 
AI压缩每组剧情为适配剧本的精简版本
```

章节检测：扫描文本中的"第X章"、"Chapter X"等模式。

### 阶段2：分批生成大纲（核心创新）

分批策略：
| 总集数 | 策略 |
|--------|------|
| ≤15 | 一次性全部生成 |
| 16-20 | 分2批：10 + 剩余 |
| 21-30 | 分2批，尽量均分 |
| >30 | 每批≤15集，尽量均分 |

每批调后端API时，传前一批已生成的**最多10条大纲**作为上下文，带上"这些已写过请勿重复"指令。

输出结构：
```json
{
  "type": "outline",
  "settings": { ... },
  "episodes": [
    { "index": 1, "title": "XXX", "summary": "XXX" },
    ...
  ]
}
```

验证逻辑：
1. extractFirstJsonObject → 提取第一个{} JSON
2. tryRepairJson → 修复常见格式问题
3. validateOutlineResult → 确保每集有title+summary，episodes数足够
4. 失败则重试1次（带toast提示）

### 阶段3：单集剧本生成

对每一集的大纲单独生成完整剧本。优先使用本集summary作为输入（保持聚焦），summary为空才回退到全文。

每集独立推，支持逐集触发（不是全自动批量），可编辑修改。

### 阶段4：分镜草稿（Draft Shot）

从"剧本文字"转换到"可制作分镜"。每个镜头（DraftShot）：
- index: 镜头序号
- action: 动作描述（画面内容）
- dialogue: 对白
- duration: 时长（秒）
- videoPrompt: 视频生成提示词（给AI绘图/视频模型）
- firstFramePrompt: 首帧提示词
- lastFramePrompt: 尾帧提示词

状态机：DRAFTING → DRAFTED → FAILED。草稿存在localStorage，确认后才导入正式项目。

### 阶段5：AI图像/视频生成

支持：
- 按镜头单独重新生成（不浪费积分）
- 覆盖特定slot（image/video）
- 参考图引导
- WebSocket实时进度推送

### 阶段6：导入正式制片项目

导入到动漫制作项目（新建或已有）：
- 生成正式workflow
- 状态跟踪：CREATED → STORYBOARD_DONE → INFER_DONE → FAILED

## 商业化设计

| 功能 | 实现 |
|------|------|
| 积分系统 | 虚拟Coin，按模型消耗 |
| 充值 | 多档套餐，YiZF支付 |
| 管理后台 | Vue3+ElementPlus，管理模型/用户/定价/提示词模板 |
| 数据统计 | 用户行为分析、消费记录 |

## 对白泽造物的价值

### 直接可以借鉴的

1. **分批生成+上下文防重复** → 提案引擎已用
2. **JSON容错+自动重试** → 可以加到提案引擎（当前无容错）
3. **模板分离设计** → 训练营课程可以拆预设模板
4. **小说章节检测+分组** → 漫剧训练营第6课「从小说到剧本」的AI辅助

### 值得关注的模式

1. **草稿→提交设计**（先本地再确认）→ 防止误操作
2. **积分+订阅双轨支付** → 如果未来漫剧训练营要做成平台
3. **WebSocket实时进度推送** → 改善用户体验

### 与训练营的互补

AnimaHub教不了方法论，但能不能用学员自己写出来的东西做对比评测？
- 学员写剧本 → 用AnimaHub风格生成参考视频 → 学员对比自己的分镜
- 学员画分镜 → 用参考图理解「AI会怎么表现」
