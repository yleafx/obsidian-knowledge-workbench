---
name: workbench-capture
description: 用户明确要求收录学习记录、文章或讨论，或已授权在指定范围自动收录新的非敏感知识时使用。
---
# 收录
先确定目标、来源、授权；用 workbench-recall 查重。默认只收录用户选中的资料，不保存原始全部聊天。涉及敏感/公司/私人/第三方内容不得擅自归档或上传；事实与推测分开。需要网页正文且用户明确选中公开 URL 时可用 defuddle，先判断可用性，提取不到就说明。写前读取官方 Markdown 格式 Skill。
将正文摘要写为临时 UTF-8 Markdown 文件，调用 `python3 tools/workbench.py capture --title "主题" --source "真实来源" --body-file /path/to/draft.md`。只有用户明确同意此类新内容自动整理为 seed 时加 `--allow-maintain`，这不是远端推送授权。重读新路径。已有同主题来源先给更新建议，无覆盖。仅在用户明确授权私有同步并核实远端后，可按已选择的同步方案保存；Git 用户若明确授权 AI 新非敏感 seed 即时推送，在实际核实 private 及内容安全后按 docs/sync.md 使用 git_sync.py 单文件推送，不包含旧笔记/普通手动编辑；直写远端则回读验证，不重复推送。报告是本地保存还是已验证远端提交。
