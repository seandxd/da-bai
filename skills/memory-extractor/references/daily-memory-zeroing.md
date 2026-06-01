# 每日记忆归零操作参考

## 触发

每天北京时间02:00（UTC 18:00）通过 cron 自动执行。

## 执行步骤

### Step 1: 读取当前记忆

```bash
cat ~/.hermes/memories/MEMORY.md
cat ~/.hermes/memories/USER.md
```

### Step 2: 检索近期对话，建立审计基准

用 `session_search(limit=5)` 检索最近48小时的会话摘要，了解用户最新活动。

重要：归零前应先理解当天发生了什么，避免误删刚存的新事实。特别注意最近会话中新增的战略决策型记忆——这些往往写得长，最容易在压缩中被误认为噪声。

### Step 4: 逐条审查 (MEMORY.md)

对照清单（按优先级）：
- ⭐ [优先0] **新战略决策/用户偏好（48h内添加）？** → 保持原样，勿压缩。最常发生在飞书/远程会话后注入的长条目，往往超过80字。如果是 → 跳过
- ❓ [优先1] **过时？** 路径变了？项目状态变了？配置改了？
- ❓ [优先2] **重复？** 同一条事实是否在 MEMORY 和 USER 之间重复，或同一文件内出现两次？
- ❓ [优先3] **噪声？** 是 TODO / 任务状态 / 单次事件 / 临时笔记？如果是 → 删
- ❓ [优先4] **准确？** 用户有没有纠正过这条信息？
- ⚠️ [特殊] **长条目（>80字）？** → 查session_search确认是否为近期注入的战略内容。不明确 → 宁留勿删

### Step 5: 逐条审查 (USER.md)

- ❓ 和 MEMORY.md 有重复的用户画像？应归 USER 的就挪过去，删 MEMORY 中的副本
- ❓ 冗长条目可压缩？长段落可用缩写合并
- ❓ 哲学话/套话（"彼此辅助相互成就"类）？如果是纯关系描述无事实 → 删

### Step 6: 执行操作

所有操作通过 `patch` 工具在 cron 上下文中执行（memory tool 不可用）。

```patch
# 删除噪声条目
patch(path="MEMORY.md", old_string="TODO条目内容", new_string="")

# 更新条目
patch(path="MEMORY.md", old_string="旧描述", new_string="新描述")

# 追加新条目
patch(path="MEMORY.md", 
      old_string="最后一条内容",
      new_string="最后一条内容\n§\n新条目内容")
```

### Step 7: 输出报告

使用标准化格式推送日报给用户。

## 常见操作类型

| 类型 | 判断标准 | 处理 |
|------|---------|------|
| 过时路径 | /opt/data/ → 不再存在的Docker路径 | 更新为 ~/.hermes/ 等效路径 |
| 待补skill笔记 | "三个Agent缺陷(待补skill)"类 | 删除（属任务状态），建议归档为skill |
| 哲理表述 | "定力原则"类已内化到persona | 压缩保留核心，删除过度阐述 |
| 定价/配置 | 业务关键数据 | 保留不变 |
| 重复跨仓 | 同一条事实出现在MEMORY和USER | 保留各仓角色定位，不强制去重 |

## Windows/MSYS 陷阱

本机为 git-bash (MSYS) 环境，以下命令行为与 Linux 不同：

| 误用 | 现象 | 正确做法 |
|:----|:----|:---------|
| `python3 -c "..."` | exit 49，无输出 | 用 `python -c "..."` |
| `open('/c/Users/...')` 在 Python 中 | FileNotFoundError | 用 `os.path.expanduser('~/.hermes/...')` |
| `wc -m MEMORY.md` | 返回字节数（中文 x3），严重高估 | 用 `python -c "len(open(path).read())"` |
| `cat` 读记忆文件 | 终端编码问题可能乱码 | 用 `read_file(path)` 工具 |

**字符计数模板**（每日归零必用）：

```python
import os
path = os.path.expanduser('~/.hermes/memories/MEMORY.md')
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()
entries = [e.strip() for e in content.split('§') if e.strip()]
print(f'Total chars: {len(content)}, Entries: {len(entries)}')
```
