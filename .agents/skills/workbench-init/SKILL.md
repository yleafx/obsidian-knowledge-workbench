---
name: workbench-init
description: 用户要求帮我初始化知识工作台、第一次使用模板、初始化已有 Obsidian vault 时使用。提供无账号冷启动和可选同步增强。
---
# 初始化
1. 验证当前项目目录；若目标是已有 vault，要确认该路径并先备份，不将公开模板当作私人远端。阅读 AGENTS.md 和 docs/getting-started.md。若 AI 不支持 Skill 自动发现，直接读取本文件。
2. 有 Python 3.10+ 时运行 `python3 tools/workbench.py doctor`；无 Python 则解释基础 Markdown 仍可使用，只有用户选择才安装。不得要求 Obsidian 正在运行。
3. 用一个短问题确认同步选项：沿用已有同步、纯本地、自有私有 GitHub、Obsidian Sync、iCloud、其他网盘。默认沿用已有方式（无同步则 local），只记录选择，不迁移目录、不开账号、不联网传文件。云端需要另行验证储存访问，见 docs/sync.md。
4. 询问是否希望 AI 自动收录非敏感知识及是否每日/每周维护。默认关闭，明确授权后在所用 AI 设置，仅限选定知识域。停止/调整由用户选择。不要把聊天历史全量写入。不要承诺克隆仓库即创建定时任务。
5. 先运行 `python3 tools/workbench.py init --sync <模式>`（预览）；核实目录后运行同一命令加 `--apply`。已存在配置绝不覆盖；已有库若未引入模板文件，走 workbench-upgrade 使用正式升级包，不复制私人模板目录。
6. 运行 `python3 tools/workbench.py doctor` 与 `python3 tools/workbench.py search "工具调用"`；有演示笔记时应命中；可运行 `python3 -B -m unittest discover -s tools -p test_workbench.py` 验证临时目录中的完整闭环。在临时目录演示收录→整理→检索，或用户要求才在自己库新增实际资料。区分已验证本地与未验证云端。
7. 选择 GitHub 且已有经过授权的私有 origin 时，单独询问是否需要自动拉取和新知识即时提交；按 docs/sync.md 使用 git_sync.py 先预览/验收再启用。Mac 后台任务另需用户确认，不要求 Obsidian 打开。其它同步方式保持原状；不得自动创建仓库或推送。
8. 完成后只告知当前模式、测试结果、待用户授权的可选项目和一个可尝试提示。重复初始化不起副作用。
