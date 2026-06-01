# AiToEarn MCP 集成方案

> 研究日期：2026-05-11
> 仓库：yikart/AiToEarn（10.1k⭐）
> 描述：面向OPC/创作者的全链路AI内容营销平台——Monetize·Publish·Engage·Create

## 核心能力

| Agent | 能力 | 对白泽的价值 |
|:------|:-----|:------------|
| **Publish** | 一键分发12+平台（小红书/知乎/B站/抖音/快手/YouTube/TikTok/FB/IG等） | ✅ 解决多平台发布瓶颈 |
| **Engage** | 自动互动（点赞/收藏/关注）+ AI回复评论 + 品牌监测 + 评论挖掘 | ✅ 覆盖白泽目前无人做的互动环节 |
| **Monetize** | CPS/CPE/CPM结算、内容交易市场、线下商户推广 | ⏳ 以后用 |
| **Create** | AI内容生成 | ⚠️ 大白已有，需评估是否互补 |

## MCP 集成方式

AiToEarn 支持标准 MCP 协议（HTTP transport），可直接接入 Hermes。

```yaml
# Hermes config.yaml 配置
mcp_servers:
  aitoearn:
    url: "https://aitoearn.ai/api/unified/mcp"  # 国际版
    headers:
      x-api-key: "你的API-Key"
```

| 环境 | MCP 地址 | SSE 地址 |
|:----|:---------|:---------|
| 中国版 | `https://aitoearn.cn/api/unified/mcp` | `https://aitoearn.cn/api/unified/sse` |
| 国际版 | `https://aitoearn.ai/api/unified/mcp` | `https://aitoearn.ai/api/unified/sse` |

认证方式：`x-api-key` header

## 集成后的白泽发布流程

```
大白写初稿 → 谷主审稿 → 公众号发布（主阵地）
                          ↓
                    AiToEarn改写成各平台版本
                          ↓
                    小红书/知乎/B站 自动分发
                          ↓
                    各平台评论自动AI回复 + 引流到公众号
                          ↓
                    品牌监测结果回流素材池
```

## 前置条件

1. 到 [aitoearn.ai](https://aitoearn.ai) 注册获取 API Key
2. 国际版需走 VPN（韩国春川节点）
3. 国内版用 `aitoearn.cn`
4. 白泽目前以图文内容为主——视频分发能力暂用不上，漫剧课上线后可启用

## 注意事项

- 已验证存在可用 MCP 服务器（不是 deprecated 的那个）
- 官方提供了 Claude Desktop / Cursor 的 MCP 配置示例，Hermes 配置方式完全兼容
- 首次集成前建议 `cronjob action=test` 验证连通性
