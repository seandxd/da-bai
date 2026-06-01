# SkillLens 实证依据：为什么需要独立审稿机制

## 核心发现（arXiv 2605.23899）

微软研究院 2026年5月发布的 SkillLens 论文发现：

> **单个 AI 评委判断两份 skill 哪个更好，准确率只有 46.4%。**
> 这比扔硬币（50%）还差 3.6 个百分点。

这意味着：**不设独立评审机制的内容评估，本质上不可信。**

## 对白泽内容审核的意义

白泽的 content-reviewer 审核模式（7关递进 + 三签检测 + 独立模板输出）与 SkillLens 的药方天然对齐：

| SkillLens 三个关键维度 | 白泽 content-reviewer 对应设计 |
|:---------------------|:-----------------------------|
| **失败模式编码** | 失败模式与兜底树表（触发条件/一线修复/仍失败兜底） |
| **可执行具体性** | 去AI味检测（禁用"建议/可以考虑/根据情况/灵活把握"） |
| **高风险行动黑名单** | 反例黑名单（代笔改稿/心软放行/代位决策等） |

## 工程判断

- 单次人工审稿 + 结构化输出 → 准确率从 46.4% 提升到 73.8%
- 白泽的 7 关递进模式 + 独立模板 → 实测达到更高的分辨力（见达尔文 2.0 基线评估）
- 关键决策必须人审——rubric 能识别粗放问题，fine-grained 质量差异需要人的判断力

## 来源

- arXiv 2605.23899《From Raw Experience to Skill Consumption: A Systematic Study of Model-Generated Agent Skills》（项目代号 SkillLens）
- arXiv 2605.23904《SkillOpt: Executive Strategy for Self-Evolving Agent Skills》
- 达尔文.skill 2.0（https://github.com/alchaincyf/darwin-skill）—— 将上述论文吸收到实用评分框架的白泽版本
