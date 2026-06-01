# baize-ip-demo 商业化改造指南（概要）

**文件位置**：`/opt/data/baize-ip-demo/BAIZE-IP-COMMERCIALIZATION-GUIDE.md`（921行）

**背景**：用户（谷主/戴旭东）看了 `baize-ip-demo`（Gradio三页应用）界面，认可「思路OK」，要求改成可商业化的 MVP，用于客户演示。

**改造方向**：从「技术Demo」→「IP商业化提案引擎」
- 页面1（AIGC管线）：删 ComfyUI 依赖 → 调 DeepSeek 出视觉策略报告
- 页面2（RAG基因库）：删 torch/sentence-transformers → BM25 + DeepSeek 语义检索
- 页面3（商业决策）：保留 DeepSeek 链式推理 → 输出对齐白泽五条产品线+报价
- 零重型依赖，Windows 可跑

**对接说明**：这份文档可以直接丢给 DeepSeek Chat / Trae / Claude Code 等 AI 工具，让它们按文档执行改造。文档包含完整的逐文件新代码、安装说明和验收清单。
