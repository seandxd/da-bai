# memory_extract.py

实际脚本位于：`~/AppData/Local/hermes/scripts/memory_extract.py`

## 用法

```bash
# 人类可读报告
python memory_extract.py --input session.txt

# JSON输出（供程序消费）
python memory_extract.py --input session.txt --json

# 管道模式
cat session.txt | python memory_extract.py
```

## 输出格式（JSON模式）

```json
[
  {
    "type": "add|replace",
    "target": "memory|user",
    "content": "事实陈述（30字以内）",
    "old_text": "仅replace时需要，标识被替换的内容"
  }
]
```

## 触发时机

- 复杂任务完成后（5+ tool calls）
- 用户主动说「记住」「别忘了」
- 用户纠正你时
- 话题切换时（配合 memory-architecture 的话题压缩规则）
