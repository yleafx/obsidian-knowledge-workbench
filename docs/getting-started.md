# 初始化与冷启动

下载/解压 → 让 AI 打开该文件夹 → 「帮我初始化知识工作台」。

- 默认纯本地、自动收录与自动推送均关闭；只创建空目录和工作台配置，当前 vault 不改名、不迁移。
- 有现成云同步就选择 existing（沿用），需要 GitHub/Obsidian Sync/iCloud 可选对应模式，配置是记录偏好，不是连接账号或启动同步。
- 手动操作也可：`python3 tools/workbench.py doctor`，`python3 tools/workbench.py init --sync local` 预览，`python3 tools/workbench.py init --sync local --apply` 应用。重复执行不覆盖设置；Windows 用 py -3。
- 已有 vault 的用户：勿把模板直接覆盖到自己的目录；抓取 V2 正式升级包，用发布版 CLI 指向原目录执行预览及升级后再初始化。备份先行。
- 本地验收：`python3 tools/workbench.py search "工具调用"` 应找到虚构演示。用户可以让 AI 收录一条真正的新知识，再启动新会话问同一主题。模型须给出命中文件与日期，不能只答通用知识。
- 文件权限与 AI 登录由用户自己选择。没有 Obsidian、没有账户也能访问 Markdown；可选 Obsidian 插件仅用于画面。
