#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 Day22~Day168 的大纲与每天占位 md。

数据来源：notes/study-plan.md 第五节「24 周路线图」。
规则：主题严格照抄计划；每天占位 md 只写「能确定的」——
      标题 / 阶段 / 主题 / 当天要做的事 / 验收题方向，
      所有「实测结论 / 踩坑记录 / 完成的 block id」一律留空，
      因为那些只能当天跑出来，预写就是编造。
"""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PLAN = REPO / "notes" / "study-plan.md"
OUTLINE_DIR = REPO / "notes" / "outline"

# 每周所属阶段（第 4 周起；第 3 周 Day15~21 已基本完成，Day21 当天在做）
WEEK_PHASE = {
    4: "P1 地基：Python / Prompt / Function Calling",
    5: "P2 RAG 检索增强",
    6: "P2 RAG 检索增强",
    7: "P3 Agent 内核",
    8: "P3 Agent 内核",
    9: "P3 Agent 内核",
    10: "P3 Agent 内核",
    11: "P3 Agent 内核",
    12: "P4 主流框架",
    13: "P4 主流框架",
    14: "P4 主流框架",
    15: "P5 记忆与协议",
    16: "P5 记忆与协议",
    17: "P5 记忆与协议",
    18: "P6 工程化",
    19: "P6 工程化",
    20: "P6 工程化",
    21: "P7 实战与作品集",
    22: "P7 实战与作品集",
    23: "P7 实战与作品集",
    24: "P7 实战与作品集",
}

text = PLAN.read_text(encoding="utf-8")

# 抓所有 "DayN 主题" 行，格式如：- [ ] **Day22** Token 与成本：会算钱才会做产品
pat = re.compile(r"- \[[ x]\] \*\*Day(\d+)\**\s+(.+)")
days = {}
for m in pat.finditer(text):
    n = int(m.group(1))
    title = m.group(2).strip()
    # 去掉计划里的注释箭头「←」及之后内容（那些是历史备注，不属于主题）
    title = re.split(r"\s*←", title)[0].strip()
    # 去掉可能的尾随空格
    days[n] = title

# 只保留 Day22~Day168（147 天）
future = {n: days[n] for n in sorted(days) if 22 <= n <= 168}
assert len(future) == 147, f"期望 147 天，实际 {len(future)} 天"

def week_of(day):
    return (day - 1) // 7 + 1

# 生成大纲总文件
lines = []
lines.append("# AI Agent 学习大纲 · Day22~Day168（147 天）\n")
lines.append("> 生成于 2026-11-28。主题严格照抄 `notes/study-plan.md` 第五节，未改写。\n")
lines.append("> 这份是大纲，不是成品：只写「每天做什么」，不写「结果是什么」。\n")
lines.append("> 每天的实测结论、踩坑、block id，只能当天跑出来再填进对应的 `DayNN.md`。\n")
lines.append("")

cur_week = None
for n in sorted(future):
    w = week_of(n)
    if w != cur_week:
        cur_week = w
        lines.append(f"\n## 第 {w} 周 · Day{(w-1)*7+1}-Day{w*7}（{WEEK_PHASE.get(w, '')}）\n")
    lines.append(f"- [ ] **Day{n}** {future[n]}")

lines.append("")
outline_text = "\n".join(lines)
(OUTLINE_DIR / "README.md").write_text(outline_text, encoding="utf-8")

# 生成每天占位 md
TEMPLATE = """# Day{n} · {title}

> 阶段：{phase}
> 主题：{title}
> 状态：未开始（本文件是占位，结论待当天实测后填写）

---

## 今天要做什么

（当天补充：具体实验、脚本、跑法）

## 验收题

（当天补充：一道能检验理解的选择题或一句话问答）

## 关键代码

```python
# 当天补充
```

## 记忆锚

> （当天补充：一句话，能让你一周后还记得今天学了什么）

## 实测结论

（此栏当天跑完再填，预填即编造）
"""

count = 0
for n in sorted(future):
    phase = WEEK_PHASE.get(week_of(n), "")
    content = TEMPLATE.format(n=n, title=future[n], phase=phase)
    (OUTLINE_DIR / f"Day{n}.md").write_text(content, encoding="utf-8")
    count += 1

print(f"生成完成：大纲 README.md + {count} 个占位 DayNN.md，共 {len(future)} 天")
