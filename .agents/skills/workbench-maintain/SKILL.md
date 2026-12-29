---
name: workbench-maintain
description: 对用户明确允许自动整理且标记 auto_maintain:true 的有限新输入做每天增量整理，不自动重写历史。
---
# 增量维护
`python3 tools/workbench.py inbox` 列出候选及 digest；只读 state=pending、status=inbox、auto_maintain:true 的最多 5 项。逐条核实来源、隐私、重复与价值，不访问未授权 URL，不读日志。AI 产生简洁、可复用且已核实摘要后使用 workbench-organize/promote，结果独立 seed，原始未改；digest 变化、相同源、已有主题或证据不足则仅建议。没有新内容不打扰用户。不创建任务或自动上传，除非用户另行明确授权私有同步。每周建议使用 review。
