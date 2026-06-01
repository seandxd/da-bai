#!/usr/bin/env python3
"""
白泽自动记忆萃取引擎 · Phase 1
=================================
从会话文本中自动提取值得记住的信息，输出为 memory tool 可执行的指令。
零额外依赖，只用标准库 + DeepSeek API。

用法：
  # 从文件读取会话文本
  python memory_extract.py --input session_log.txt

  # 从标准输入读取
  python memory_extract.py < session_log.txt

  # 只输出 JSON 供程序消费
  python memory_extract.py --input session_log.txt --json

输出：
  默认输出人类可读的报告 + memory 指令
  --json 模式输出结构化 JSON（可供 Hermes 自动执行）

原理：
  每次会话结束时调用，让 LLM 分析本轮对话中哪些信息值得长期记住。
  自动判断：新增 / 更新 / 跳过（过时信息）。
"""

import os
import sys
import json
import re
import argparse
from datetime import datetime

# ─── 配置 ─────────────────────────────────────────

ENV_PATH = os.path.expanduser("~/.hermes/.env")
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEEPSEEK_MODEL = "deepseek-chat"  # 用便宜的分析模型，不用 flash

# 记忆类型定义
MEMORY_TARGETS = {
    "memory": "个人笔记 — 环境事实、项目约定、工具配置、可复用经验",
    "user": "用户画像 — 用户身份、偏好、习惯、沟通风格",
}

# ─── API 工具 ─────────────────────────────────────

def get_deepseek_key():
    """从 .env 文件读取 DeepSeek API Key"""
    try:
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("DEEPSEEK_API_KEY="):
                    return line.split("=", 1)[1].strip()
    except FileNotFoundError:
        print(f"❌ .env 文件未找到: {ENV_PATH}", file=sys.stderr)
        sys.exit(1)
    print("❌ 未找到 DEEPSEEK_API_KEY", file=sys.stderr)
    sys.exit(1)


def call_deepseek(system_prompt, user_prompt, temperature=0.3):
    """调用 DeepSeek API"""
    api_key = get_deepseek_key()
    url = f"{DEEPSEEK_BASE_URL}/chat/completions"

    payload = json.dumps({
        "model": DEEPSEEK_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": 2000,
    }).encode("utf-8")

    req = __import__("urllib.request").request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )

    try:
        resp = __import__("urllib.request").request.urlopen(req, timeout=60)
        result = json.loads(resp.read().decode("utf-8"))
        return result["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"❌ API 调用失败: {e}", file=sys.stderr)
        return None


# ─── 记忆萃取系统提示 ──────────────────────────────

EXTRACT_SYSTEM_PROMPT = """你是一个记忆萃取引擎。你的任务是从一段 AI 助手与用户的对话中，提取值得长期记住的信息。

你只关心四类信息：
1. 用户身份/角色/背景（如：职位、公司、项目、姓名）
2. 用户偏好/习惯/沟通风格（如：喜欢简洁、英文回答、先看方案再决定）
3. 环境/工具/配置事实（如：Windows 系统、项目使用 pytest、API key 放在某处）
4. 稳定的工作流程/约定/决策理由（如：PR 必须关联 Issue、格式用 Markdown）

你**不关心**的信息：
- 日常问候和寒暄
- 临时性任务状态（如：今天写了某篇文章、修复了某个 bug、提交了某个 PR）
- 单次事件（如：刚才搜索到了一个工具）
- 情绪化的表达

对于每条要记住的信息，判断是「新增」还是「更新」：
- 新增：之前没有记录过的全新事实
- 更新：之前有记录但信息更准确/更完整了

输出格式要求：
每条记忆是一个 JSON 对象，整体输出一个 JSON 数组。
如果没有任何值得记住的信息，输出空数组 []。

每条记录的格式：
{
  "type": "add" 或 "replace",
  "target": "memory" 或 "user",
  "content": "事实描述（一句话，30字以内）",
  "old_text": "如果是 replace 模式，填写被替换内容的唯一标识片段"
}

规则：
- content 必须是**简洁的事实陈述句**，不是任务描述
- 每条不超过 30 字
- 同一类事实合并成一条，不分多条
- 不确定是否值得记的，宁缺毋滥"""


def extract_memories(conversation_text):
    """调用 LLM 从会话文本中提取记忆"""
    user_prompt = f"""请分析以下对话，提取值得记住的信息。

对话内容：
---
{conversation_text[:15000]}
---

输出 JSON 数组，每条含 type/target/content/old_text 字段。
如果没有任何值得记住的信息，输出 []。"""

    result = call_deepseek(EXTRACT_SYSTEM_PROMPT, user_prompt)
    if not result:
        return []

    # 尝试解析 JSON
    try:
        # 先尝试直接解析
        memories = json.loads(result)
    except json.JSONDecodeError:
        # 从 markdown 代码块中提取
        json_match = re.search(r'```(?:json)?\s*([\s\S]*?)```', result)
        if json_match:
            try:
                memories = json.loads(json_match.group(1))
            except json.JSONDecodeError:
                # 尝试找方括号内容
                array_match = re.search(r'\[[\s\S]*\]', result)
                if array_match:
                    try:
                        memories = json.loads(array_match.group())
                    except json.JSONDecodeError:
                        print(f"⚠️ JSON 解析失败，原始响应:\n{result[:500]}", file=sys.stderr)
                        return []
                else:
                    print(f"⚠️ 未找到 JSON，原始响应:\n{result[:500]}", file=sys.stderr)
                    return []
        else:
            print(f"⚠️ 未找到 JSON 代码块，原始响应:\n{result[:500]}", file=sys.stderr)
            return []

    return memories


# ─── 输出格式化 ──────────────────────────────────

def format_human_report(memories):
    """生成人类可读的报告"""
    if not memories:
        return "📭 本轮会话无新信息需要记忆。\n"

    lines = ["═══════════════════════"]
    lines.append("🧠 白泽记忆萃取报告")
    lines.append(f"   {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("═══════════════════════")

    adds = [m for m in memories if m.get("type") == "add"]
    replaces = [m for m in memories if m.get("type") == "replace"]

    if adds:
        lines.append(f"\n📝 新增记忆 ({len(adds)}条)：")
        for m in adds:
            target_icon = "👤" if m.get("target") == "user" else "📎"
            lines.append(f"  {target_icon} [{m['target']}] {m['content']}")

    if replaces:
        lines.append(f"\n🔄 更新记忆 ({len(replaces)}条)：")
        for m in replaces:
            target_icon = "👤" if m.get("target") == "user" else "📎"
            lines.append(f"  {target_icon} [{m['target']}] {m['content']}")

    lines.append(f"\n要执行，请调用 memory tool 执行以上操作。")
    lines.append("═══════════════════════\n")

    return "\n".join(lines)


def format_json_output(memories):
    """生成 JSON 输出"""
    return json.dumps(memories, ensure_ascii=False, indent=2)


# ─── 主入口 ──────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="白泽记忆萃取引擎")
    parser.add_argument("--input", "-i", help="会话文本文件路径")
    parser.add_argument("--json", "-j", action="store_true", help="以 JSON 格式输出")
    args = parser.parse_args()

    # 读取会话文本
    if args.input:
        try:
            with open(args.input, "r", encoding="utf-8") as f:
                conversation = f.read()
        except FileNotFoundError:
            print(f"❌ 文件未找到: {args.input}", file=sys.stderr)
            sys.exit(1)
    else:
        # 从标准输入读取
        conversation = sys.stdin.read()

    if not conversation.strip():
        print("❌ 没有输入内容", file=sys.stderr)
        sys.exit(1)

    # 提取记忆
    memories = extract_memories(conversation)

    # 输出
    if args.json:
        print(format_json_output(memories))
    else:
        print(format_human_report(memories))


if __name__ == "__main__":
    main()
