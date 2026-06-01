# 大白 · 白泽AI认知中台

> 白泽造物的AI认知中台。记忆、技能、知识库的完整备份。

## 目录结构

```
├── MEMORY.md           # 长期记忆（项目线、准则、经验）
├── USER.md             # 用户画像（谷主偏好、风格、决策模式）
├── config.yaml         # Hermes Agent 配置文件
├── skills/             # 技能库
│   ├── content-writer/           # 内容创作官
│   ├── content-reviewer/         # 内容审核官
│   ├── curatorial-content/       # 策展思维内容创作
│   ├── huayuhua-brainstorm/      # 华与华式营销脑暴
│   ├── guozhu-ip-activation/     # 谷主IP数智活化
│   ├── baize-geo/               # GEO判断框架
│   ├── baize-token-optimization/ # Token优化方案
│   ├── trend-radar/              # 趋势雷达系统
│   ├── memory-extractor/         # 记忆萃取引擎
│   ├── deploy-webapp/            # Web应用部署
│   ├── server-ops/               # 服务器运维
│   ├── darwin-skill/             # 达尔文skill自优化引擎 (v2.1)
│   └── ... (30+ skills)
├── scripts/             # 工具脚本
├── trend-analysis/      # 行业趋势分析
└── README.md
```

## 数据说明

- **记忆文件**：每会话自动维护，每日凌晨归零清理
- **技能库**：基于Hermes Agent SKILL.md格式，MIT协议
- **趋势分析**：每日研究外部内容的萃取沉淀

## 备份频率

手动触发，按需备份。
