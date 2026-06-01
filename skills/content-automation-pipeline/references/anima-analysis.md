# AnimaHub 研究报告

> 2026-05-08 初版分析 → 2026-05-12 更新：确认该仓库为谷主共享账号（15673312611）下的自有项目
> 定位：AI漫剧/动漫/短剧/动态漫全自动创作平台
> 分析目标：评估其架构设计、商业模式，以及对我们漫剧训练营的借鉴价值

## 📌 2026-05-12 关键更新

| 发现 | 说明 |
|:----|:-----|
| **谷主自有仓库** | AnimaHub 在共享GitHub账号 `15673312611` 下，谷主可直接使用源码、部署、定制 |
| **自有课件已存在** | AnimaHub 自有 3天2夜课件《AniManju AI影像导演实战营》，含完整六大模块（见课程大纲） |
| **现场安装可行** | AnimaHub 可现场安装在学员电脑上（Java + MySQL + Docker Compose 或轻量版），非常适合线下培训场景 |
| **讲师团队** | AnimaHub 有自己的讲师团，谷主角色为协调方而非讲师 |
| **可作为协同工具** | 谷主可协调 AnimaHub 团队为高校教师培训/共创营提供工具+讲师支持 |

### 课件结构（AnimaHub 官方3天2夜版）

| 时间 | 模块 | 核心内容 |
|:----|:-----|:---------|
| Day1 上午 | ①业务前景+工作流初探 | 案例赏析、一键成片演示、工作台概览 |
| Day1 下午 | ②一切的开始（资产创作） | AI导演调教、角色一致性、场景资产规划、风格化 |
| Day1 夜间 | 资产黑客松 | 角色定妆、场景概念、风格指南、崩坏修复 |
| Day2 上午 | ③叙事与镜头语言 | 剧本大纲→详细剧本→AI医生→分镜制作 |
| Day2 下午 | ④视频生成实战 | 分镜→成片、关键帧技术、长镜头 |
| Day2 夜间 | 动态影像冲刺 | 30秒关键帧、高阶技术工坊 |
| Day3 上午 | ⑤人机协同剧本创作 | 故事板工作流、导演优化、深度共创方法论 |
| Day3 下午 | ⑥后期合成与交付 | 展映+复盘+结业 |

**2天1夜高校培训版**（本会话新设计）见 `baize-manhua-course-plan` skill 的 高校教师培训版章节。

## 项目速览

| 项目 | 数据 |
|------|------|
| 仓库 | github.com/15673312611/AnimaHub |
| 授权 | MIT（代码内无LICENSE文件，实际以README标注为准） |
| 前端 | Next.js 16 + React 19 + TypeScript + TailwindCSS 4.1 |
| 后端 | Spring Boot 3.2 + MySQL 8（Java，未开源） |
| 部署 | Docker Compose / 宝塔面板（独立端口3105） |
| 在线体验 | anima.cutb.cn |
| 联系方式 | 微信：soe303（README中有，说明活跃运营） |

## 核心功能

### 剧本工坊（Script Workshop）— 最相关的模块

```
小说/文本导入
    ↓
AI自动拆解为分镜脚本
    ↓
角色提取 → 场景规划 → 分镜生成 → AI图像生成 → 视频合成
    ↓
AI Agent Workflow 全自动创作管线（可配置各环节模型与参数）
```

支持参数：
- 视觉风格：动画 / 真人
- 叙事方式：纯解说 / 半解说 / 纯对话
- 语气/题材：悬疑、反转、甜宠、热血等自由输入
- 集数 + 单集时长 + 平均镜头秒数 → 自动计算建议镜头数
- 平台预设：短视频(9:16) / YouTube(16:9)

### 前端架构（开源部分）

**页面结构：**

```
app/
├── admin/          # 管理后台
├── ai-image/       # AI图像生成页
├── anime-project/  # 项目页
├── assets/         # 素材资产管理
├── characters/     # 角色库
├── create-simple/  # 快速创作
├── dashboard/      # 用户仪表盘
├── login/          # 登录
├── register/       # 注册
├── script-workshop/# 剧本工坊（核心！）
├── scripts/        # 已有剧本列表
├── settings/       # 用户设置
└── videos/         # 视频作品
```

**前端技术栈特点：**
- framer-motion 动画库 — 交互流畅
- @stomp/stompjs + sockjs-client — 实时推送（AI任务进度）
- lucide-react — 图标库
- jszip — 批量下载作品
- class-variance-authority + tailwind-merge — 组件样式管理

### 后端（未开源，从API推测）

推测后端模块：
1. **AI模型网关**：路由到 Nanobanana / Midjourney / 即梦 等多个模型
2. **Agent Workflow引擎**：剧本→分镜→图像→视频的AI流水线调度
3. **积分/支付系统**：虚拟币充值+按模型消耗计费
4. **WebSocket推送**：STOMP协议实时推送任务进度
5. **文件管理**：角色库/场景库/道具库/特效库的CRUD
6. **管理面板**：自定义Claude手写的独立Vue 3后台

### AI Agent Workflow 中的结构化输出设计

剧本工坊的前端核心逻辑（types.ts + json.ts + prompt.ts）揭示了一个重要的设计模式：

```typescript
// 类型系统约束 AI 输出结构
export interface ScriptWorkshopOutlineResult {
  type: "outline";
  settings?: ScriptWorkshopSettings;
  episodes: any[];
}

export interface ScriptWorkshopSettings {
  visualStyle: "anime" | "live_action";
  narrativeMode: "narration_only" | "mixed" | "dialogue_only";
  episodesCount: number;
  episodeDurationSec: number;
  avgShotSec: number;
  platformPreset: "short_video" | "youtube";
  aspectRatio: "9:16" | "16:9";
}
```

**JSON修复引擎**（json.ts）：AI输出的JSON通常有格式问题（缺逗号、多余换行、markdown包裹），AnimaHub 实现了多层修复：
1. 去markdown代码块标记
2. 补数组元素间缺失逗号
3. 补键值对间缺失逗号
4. 去尾随逗号
5. 修复字符串内未转义换行
6. 两次尝试：原始解析 → 修复后重试

这个"先出结构化再修复"的模式和我们刚集成的Instructor异曲同工，但AnimaHub是用前端TypeScript做后期修复，Instructor是用function calling在LLM端就保证结构。

## 商业模式

用户注册 → 免费试用(有限) → 充值积分(虚拟币) → 按模型消耗计费 → 多档位套餐 → 支付网关：YiZF

**两种收费模式：**
1. **按量计费**：冲积分，每个AI模型有不同单价
2. **订阅制**：月卡/季卡/年卡（从包体积推断）

**对漫剧训练营的启发：**
- 积分+订阅双轨制适合AI工具类产品
- 按模型定价（复杂模型贵/简单模型便宜）比统一定价更合理
- "免费体验→限时/限量→付费"是标准SaaS转化漏斗

## 和咱们漫剧训练营的对比

| 维度 | AnimaHub | 白泽漫剧训练营 |
|------|---------|---------------|
| 定位 | 自助SaaS平台 | 培训+实操工作坊 |
| 用户 | 直接面向创作者 | 面向社区/街道文旅运营者 |
| AI能力 | 即梦/MJ/Nanobanana多模型 | 依赖DeepSeek API + 提示词工程 |
| 定价 | 虚拟币+套餐 | 按课程打包（6.8-9.8万） |
| 交付成果 | 纯粹AI生成视频 | AI辅助+在地文化内容+人文叙事 |
| 运营 | 独立SaaS，需持续迭代 | 高单价低频交付，重服务轻技术 |

核心区别：AnimaHub 是"AI替代人力做漫剧"，白泽是"教会人用AI做在地文化IP漫剧"。两者不直接竞争，AnimaHub 的工具能力可以作为训练营的参考。

## 技术实现的可借鉴点

| 可借鉴点 | 说明 | 适用场景 |
|---------|------|---------|
| 分镜参数化（视觉风格/叙事模式/集数时长） | 标准化输入结构 | 漫剧训练营的课程工具 |
| WebSocket实时推送进度 | 用户等待时有反馈 | baize-ip-demo的Agent页面 |
| JSON修复引擎 | AI输出天然有格式问题 | 所有和LLM打交道的地方 |
| 多模型路由 | 不同任务用不同模型 | 以后扩展时参考 |
| 积分+订阅双轨 | SaaS标准定价模式 | 如果要做在线工具 |

## 引用来源

- 源码：github.com/15673312611/AnimaHub
- 在线演示：anima.cutb.cn
- 分析日期：2026-05-08
