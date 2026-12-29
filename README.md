# AI Knowledge Workbench · V2

> 不必每天打开笔记软件。把 AI 作为知识入口，让值得留下的知识积累、被检索、再被使用。

一个开箱可用的、Obsidian 兼容的个人 Markdown 知识库模板。它延续 V1 的知识生命周期和可视化看板，同时新增 AI 初始化、自动检索、按规则收录、维护与安全升级。

## 选择你的版本

- **AI-first V2（main）**：AI 收录、检索、整理，Obsidian 用于浏览。
- **[Classic 传统版](https://github.com/yleafx/obsidian-knowledge-workbench/tree/classic)**：不依赖 AI，保留 Obsidian 内的手动知识管理与阅读候选操作。

两版使用相同的知识目录和 Markdown 元数据。

## 5 分钟开始

1. 下载 [正式 Release 的完整模板 ZIP](https://github.com/yleafx/obsidian-knowledge-workbench/releases/latest) 并解压（中文路径请用系统解压工具或 Python zipfile），或者从公开模板复制一份到**自己的本地文件夹或私有仓库**。不要把私人知识提交回本公开仓库。
2. 在支持文件访问和 Skills/AGENTS.md 的 AI（例如 Codex、Claude Code）中打开**该文件夹作为项目**。
3. 发一句话：

> 帮我初始化知识工作台

AI 会按内置初始化 Skill 检查环境、询问同步与自动整理偏好、只创建缺失配置、用示例做一次验收。普通聊天若无法读取项目文件，先把已解压文件夹交给有文件访问能力的 AI；不是在任何聊天中输入这句话就能自动访问电脑。

基础版无需 Obsidian、账号、网络、模型 API Key 或付费同步服务。建议 Python 3.10+（没有 Python 时可直接操作 Markdown）；不会自行安装工具或启用上传。

## 你可以直接对 AI 说

- 「帮我把这段技术讨论收录成一条可复用知识，保留来源。」
- 「上次学的内容是什么？根据知识库给我一道练习题。」
- 「按我已选中的 Inbox 内容整理成新笔记，不重复、不覆盖原文。」
- 「检查本周知识库的重复、过时和缺少证据之处，只提出建议。」
- 「帮我升级知识工作台。」

## 同一套知识库，三个可选能力层

| 能力 | 说明 |
|---|---|
| 基础 | Markdown + 5 个知识工作流 Skill + 初始化/升级 Skill + 搜索工具 |
| 本地增强 | 可选 Obsidian 看板；官方 Markdown/CLI/Defuddle Skill |
| 云端增强 | 沿用已有同步方式，另行授权 AI 访问私有存储，按需配置每日整理 / 每周复盘 |

已有 Obsidian Sync、iCloud、网盘、Git 或其他同步的用户不用迁移。**同步方式不等于 AI 的访问权限**。详见 [同步方案](docs/sync.md)。

## 文件结构

```text
AGENTS.md                  # 通用 AI 行为与安全边界
.agents/skills/              # 初始化、升级、5个工作流、3个官方Skill
Home.md                    # 可选 Obsidian 看板（只读浏览）
Inbox/                     # 原始输入
Knowledge/                 # Seed / Growing / Evergreen / Archive
Reading Candidates/        # 未筛选阅读候选
Resources/                  # 初始化创建，可存个人资料
模板/                     # 笔记模板
tools/workbench.py         # 只依赖 Python 标准库的工具
tools/git_sync.py          # 可选：私有 GitHub 安全拉取 / 单文件收录推送
docs/                      # 初始化、同步、维护、升级指南
```

生命周期：Inbox → Seed → Growing → Evergreen → Archive。分类依据 frontmatter `status`，日期优先读取 `updated` / `created` / `date`。旧目录路径不迁移。

## 可选：Obsidian 可视化界面

打开本文件夹为 vault，按需信任和启用已有的第三方插件（Dataview 等）；查看 Home.md。推荐 Obsidian 1.12.2+（Homepage 4.4.4 的最低版本）；本版已在 macOS Obsidian 1.15.1 中实际验证阅读视图、热力图、候选清单与导航。禁用插件仍可访问 Markdown 和指南，但动态看板不会渲染。无需为了与 AI 对话启动 Obsidian。Obsidian CLI 必须应用已运行和 CLI 启用；Defuddle 是可选网页提取工具，不随 Skill 安装。Style Settings 作为可选插件从其官方社区插件页面自行安装，不再随 V2 分发可执行包。详见 [第三方依赖说明](third_party/NOTICE.md)。

## 老用户安全升级

请先备份。V1 或已使用其他同步方式的 vault 不必移动或替换；下载正式 V2 升级包，向 AI 说「帮我升级知识工作台」。程序默认预览，只会识别模板管理文件；未知本地修改保留。运行 `--apply` 前确认差异。具体步骤见 [版本升级](docs/upgrade.md)。

## 不上传任何个人资料

公开仓库只含模板、虚构演示及开源依赖。初始化不连接账号、不开启自动上传。个人数据保存在自己的本地或私有存储。维护任务由自己的 AI 创建，不能通过 clone 自动安装到个人 ChatGPT 账户。许可证：本项目 MIT；第三方遵循各自许可证。
