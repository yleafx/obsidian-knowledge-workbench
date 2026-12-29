---
name: workbench-review
description: 用户要复盘、检查知识库重复、过时、缺证据或元数据问题时使用。
---
# 复盘
默认只读。运行 `python3 tools/workbench.py lint --include-inbox`，根据当前主题和日期挑选不超过五项高价值建议。同主题重复、过时需核实原文和公开来源，不能因孤立就删除。若 CLI 可用，指定相关笔记检查 links/backlinks/properties；不默认全库查询或访问私人资料。给出新知识建议、待确认修订、暂不处理，原文与既有文件不改。
