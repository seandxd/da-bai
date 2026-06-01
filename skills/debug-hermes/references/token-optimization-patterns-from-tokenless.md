# TokenLess 压缩策略研究 — 对白泽的借鉴价值

> 来源：TokenLess v0.3.0（TokenFleet-AI/tokenless, Rust, Apache 2.0）
> 研究时间：2026-05-30

## 项目定位

Rust 编写的 LLM token 优化 CLI 工具包。不是代理/中间件，而是对 tool call 的输入输出做透明压缩。

## 六种压缩策略

| 策略 | 节省 | 对白泽的价值 |
|------|:----:|:-------------|
| **Schema压缩** | ~57% | 低 — 白泽不用OpenAI Function Calling范式，无tool schema可压 |
| **Response压缩** | 26-78% | 中 — 白泽的tool result以文本为主非JSON，结构化数据少 |
| **格式路由**（TOON/HRV/CJSON） | 30-60% | 中 — 侦察兵不同数据源结构不同，可借鉴"按形状选编码"的思维 |
| **差分响应**（unified diff） | up to 95% | **高** — 重复调用场景（运维监控、定时检查）返回不变时只发diff |
| **预测量缓存**（LRU+blake3） | 近零延迟 | **高** — 重复计算跳过，用于趋势雷达的缓存去重 |
| **命令改写**（RTK） | 60-90% | 低 — 针对CLI命令输出过滤，白泽场景不适用 |

## 对白泽最有借鉴价值的三个模式

### 1. 差分响应（Differential Response）

**原理**：对重复的 tool call（如 `git status`、`curl 监控URL`），如果返回跟上一次一样，只发 unified diff 而不是完整 response。

**适用场景**：
- 每日站点运维监测：如果网站状态跟上一次相同，只发"无变化"而不是完整扫描结果
- 热点监测：如果某数据源的内容跟上一次重复，只标注"重复"而非重复写入素材池
- 任何周期性检查型 cron 任务

**实现思路**（可在prompt/logic层面实现，无需Rust二进制）：
```
首次调用 → 存储结果摘要（hash或fingerprint）
后续调用 → 对比hash → 相同则输出"[SILENT]"或"与上次一致"
```

### 2. 预测量缓存

**原理**：LRU缓存 + blake3哈希。相同输入直接命中跳过重复计算。

**适用场景**：
- 趋势雷达脚本：对同一组数据源的采集结果做哈希，同内容不重复推
- 素材池写入前排重：先查hash，已存在的跳过去重

### 3. 格式路由思维

**原理**：根据JSON结构的形状（均匀数组/深层嵌套/含约束）自动选择最佳编码。

**适用场景**：
- 侦察兵不同数据源的预处理：人民网（标题列表）→ 表格；36氪（RSS XML）→ 结构化条目；百度热搜（热词列表）→ 压缩为词云
- 素材池去重前先按源分类处理

## Hermes 插件模式

TokenLess 提供了 Hermes Agent 的 Python 插件：

- `adapters/tokenless/hermes/__init__.py` — 三个 hooks
- `transform_tool_result` — tool 返回后做 response 压缩 + TOON 编码
- `pre_tool_call` — 执行前检查环境依赖（Tool Ready）
- `on_session_start` — 初始化 session 上下文

**评估**：这个插件依赖 tokenless CLI 二进制，需要额外安装。对白泽场景来说太重了——我们不需要TOON编码，需要的是更简单的去重和缓存逻辑，这些在 prompt 或脚本层面就能实现，不增加外部依赖。

## 不适用于白泽的部分

- **TOON 格式编码**：专为 JSON structured output 设计，白泽内容以文本/分析为主
- **RuFlo 编排层**（12 workers / 8-15 agents / Vector / HNSW）：架构太重，超出白泽复杂度需求
- **RTK 命令改写**：针对 CLI 工具输出过滤，白泽不依赖 CLI 工具链

## 参考链接

- 仓库：https://github.com/TokenFleet-AI/tokenless
- 作者：TokenFleet-AI（https://github.com/TokenFleet-AI）
- 许可证：Apache 2.0
- 语言：Rust（2024 edition），纯静态二进制
- 测试：257 passing，clippy 零警告
