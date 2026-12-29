---
name: workbench-recall
description: 用户在此项目学习、写作或询问旧知识时，主动按需检索相关知识，核实来源日期。
---
# 复用
对于知识库相关请求，从问题抽取 2–5 个关键词，`python3 tools/workbench.py search <词1> <词2>`；换词或限制主题路径，最多 5 个相关结果。若无 Python 直接仅在 Knowledge/ 查文件。默认不搜 Inbox 或个人日志，仅在明确需要时加 --include-inbox。命中不等于证实，读取相关笔记，区分来源、历史、旧结论和未验证事项，回答时标注文件和日期。CLI 可用且确认当前 vault 路径时可补充 `search:context path=Knowledge limit=3`，不自动启动应用；无命中正常答复。用户是否学会需自测确认。
