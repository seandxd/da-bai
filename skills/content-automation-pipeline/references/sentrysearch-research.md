# SentrySearch 研究报告（2026-05-09）

> 开源视频语义搜索工具，⭐4,100，Apache-2.0 协议
> 仓库：`github.com/ssrajadh/sentrysearch`
> 作者：ssrajadh（活跃开发中，最近2天内更新）

## 一句话

给视频装搜索引擎——输入"红色轿车闯红灯"，自动从几十小时监控里把对应片段剪出来。

## 核心原理

不是传统OCR/字幕搜索，而是**多模态向量搜索**：

```
视频 → 切成30秒片段 → 每帧嵌入向量 → 存到 ChromaDB
                                                ↓
用户输入 "红色轿车闯红灯" → 文本嵌入 → 向量匹配 → 返回最佳片段
```

没有逐帧标注、没做字幕识别、没写中间描述。视频像素直接和文本做向量对比。

## 两大后端

| 后端 | 模型 | 费用 | 适合 |
|------|------|------|------|
| ☁️ Gemini（默认） | Google Gemini Embedding 2 | ~$2.84/小时视频 | 快速、高质量 |
| 🖥️ 本地 | Qwen3-VL（8B 或 2B） | 免费、离线 | 隐私敏感 |

本地版最低 8GB 显存跑 2B，16GB+ 跑 8B。

## 核心用法

```bash
# 1. 初始化
sentrysearch init                          # 设Gemini API key

# 2. 索引视频素材
sentrysearch index /path/to/课程录播         # 切成向量存库

# 3. 自然语言搜索
sentrysearch search "分镜讲解"              # 自动剪出片段

# 4. 按图搜视频
sentrysearch img 截图.jpg                   # 上传图片搜相似画面

# 5. 一键打码（配套 SentryBlur）
sentrysearch search "..."                   # 先搜
sentryblur faces --last                     # 自动人脸打码
sentryblur plates --last                    # 自动车牌打码
```

## 对我们（白泽造物）的价值

| 应用场景 | 价值 |
|---------|------|
| AI漫剧课程素材管理 | 几十小时录播，搜"分镜讲解"直接定位 |
| 沙龙/活动录像 | 搜"谷主发言"、"观众提问"快速剪精华 |
| 虫小绿IP创作 | 视频素材库语义搜索，不用翻文件夹 |
| 在地文化影像归档 | 搜"舞龙"、"庙会"、"老建筑"直接定位画面 |

## 部署考虑

- WSL 可用，一行 `pip install sentrysearch` 或 `uv tool install sentrysearch`
- 建议先用 Gemini 后端（免费 API key），不占本地 GPU
- 索引成本：~$2.84/小时视频，搜索几乎免费
- 如果视频素材几十小时以内，成本可忽略
- 不赶时间/AI漫剧课程制作周期长，完全值得一试

## 注意事项

- Gemini Embedding 2 仍为预览版，API 行为和价格可能变化
- 搜索质量依赖 chunk 边界——事件跨两个 chunk 可能不完美
- 本地后端需要 GPU（Mac M系列/NVIDIA），Intel Mac 不行
- SentryBlur 需要 CUDA 或 Apple Silicon
