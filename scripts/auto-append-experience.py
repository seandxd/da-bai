#!/usr/bin/env python3
"""
auto-append-experience.py — 自动追加技能执行经验到 experience.md

用法:
  python auto-append-experience.py <skill_dir> \\
    --task "<任务摘要>" \\
    --result "<执行结果>" \\
    --lessons "<学到的教训/踩坑>" \\
    --notes "<下次注意>"

每次执行追加一条 Experience Entry。若 experience.md 不存在，从模板创建。

设计参照：MUSE-Autoskill (arXiv 2605.27366) 的「技能级记忆」机制。
"""

import sys
import os
import re
from datetime import datetime

SKILL_DIR = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
TEMPLATE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "templates", "experience.md"
)
EXPERIENCE_PATH = os.path.join(SKILL_DIR, "experience.md")


def parse_args():
    args = {"task": "", "result": "", "lessons": "", "notes": ""}
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--task" and i + 1 < len(sys.argv):
            args["task"] = sys.argv[i + 1]; i += 2
        elif sys.argv[i] == "--result" and i + 1 < len(sys.argv):
            args["result"] = sys.argv[i + 1]; i += 2
        elif sys.argv[i] == "--lessons" and i + 1 < len(sys.argv):
            args["lessons"] = sys.argv[i + 1]; i += 2
        elif sys.argv[i] == "--notes" and i + 1 < len(sys.argv):
            args["notes"] = sys.argv[i + 1]; i += 2
        else:
            i += 1
    return args


def get_next_number(content):
    matches = re.findall(r'^## Experience #(\d+)', content, re.MULTILINE)
    return (max(int(m) for m in matches) + 1) if matches else 1


def append_experience():
    args = parse_args()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    if not os.path.exists(EXPERIENCE_PATH):
        if os.path.exists(TEMPLATE_PATH):
            with open(TEMPLATE_PATH, encoding="utf-8") as f:
                content = f.read()
        else:
            content = "# Experience File\n\n（该 skill 的跨任务执行经验积累）\n\n---\n\n"
        with open(EXPERIENCE_PATH, "w", encoding="utf-8") as f:
            f.write(content)

    with open(EXPERIENCE_PATH, encoding="utf-8") as f:
        old = f.read()

    num = get_next_number(old)
    entry = f"""

---

## Experience #{num}

**时间：** {now}
**任务：** {args['task']}

### 执行结果

{args['result']}

### 经验教训

{args['lessons']}

### 下次注意

{args['notes']}

"""

    with open(EXPERIENCE_PATH, "a", encoding="utf-8") as f:
        f.write(entry)

    print(f"[OK] Appended Experience #{num} to {EXPERIENCE_PATH}")


if __name__ == "__main__":
    append_experience()
