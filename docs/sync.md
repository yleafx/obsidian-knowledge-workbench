# 同步与云端使用：同一知识库，不同存储方式

| 模式 | 本地 AI | 电脑关机的云端 AI |
|---|---|---|
| local | 可访问本机文件 | 无 |
| existing（沿用） | 已下载并授权的文件 | 取决于现有服务和 AI 授权 |
| git（自有私有仓库） | 本地 Git / Markdown | 需连接自有私人仓库，验证读写 |
| obsidian-sync | 本地同步的 vault | 可另行配置官方 Headless Sync 与账户/订阅 |
| icloud / other | 本机已下载文件 | 需额外授权服务或连接设备；不能假定可用 |

[Obsidian 官方同步说明](https://help.obsidian.md/sync-notes) · [Headless](https://help.obsidian.md/headless) · [Codex Cloud 环境](https://learn.chatgpt.com/docs/environments/cloud-environments)。

初始化只保存模式。不要为已同步的 vault 再打开一套同步服务，避免冲突。Git 用户创建**自己的私有库**，核实 origin、可见性和授权，现有公开项目只用来获取版本。严禁默认将知识 push 回公开模板。云环境选自己的仓库、限制网络和凭证、用虚构笔记测试。手机与电脑取决于写入位置：
- 本地写入：需要既有同步机制。
- 远端 API 创建：GitHub 可直接产生提交；核对文件与 commit。
- 云任务编辑：工作目录不等于远端已提交；核实实际结果。
- 本地定时拉取：只在用户选择后配合安全快进，遇冲突/历史分叉停止；不要覆盖、自动 stash 或强推。
- 即时推送可选，只限用户明确授权的新非敏感知识；检查暂存、出站全部提交、目标私有性、远端是否已推进。旧笔记/个人文件另确认。模板不内置任何自动上传凭证、特定仓库、操作系统常驻任务或账户权限。

若 AI 没有相应的连接能力，本地模式仍可用；不能承诺电脑关机时连接文件夹。

## 已选择 GitHub 私有仓库时的可选增强

AI 先确认用户自有仓库的可见性为 Private（使用用户已连接的 GitHub 工具或经过授权的官方 CLI/API），确认实际 origin 和当前本地分支。没有私有仓库时，要由用户先创建或授权创建并检查初始模板文件；不擅自上传已有 vault。以下命令由 AI 按步骤执行，不要求用户记忆。

```bash
# 仅在已核实目标 private、正确 origin 和当前分支后：
python3 tools/git_sync.py configure --repo YOUR_NAME/YOUR_PRIVATE_REPO --branch main --verified-private
# 用户确认目标后记录到本地 .workbench/git-sync.json
python3 tools/git_sync.py configure --repo YOUR_NAME/YOUR_PRIVATE_REPO --branch main --verified-private --apply
# 手动完成一次安全拉取验收，不上传文件
python3 tools/git_sync.py pull
# Mac 用户可选后台拉取（预览，然后用户确认才加 --apply）
python3 tools/git_sync.py install-mac-pull --minutes 15
```

Mac 定时任务运行经审核的工具副本，不依赖 Obsidian 打开，只在登录、联网时拉取；不用它时按返回的 label 停止该 LaunchAgent。其他系统用相同 pull 命令配置本人授权的系统定时任务；当前版本未测试 Windows 定时任务。配置与调度均为可选，不适用于现有其他云同步。

只有用户明确允许 AI 收录的新非敏感 seed 即时提交推送、且本次实际检查目的地仍是 private 后，使用 `promote --sync-approved` 生成带审核标记的新 seed，然后对单个文件执行：

```bash
python3 tools/git_sync.py push-note --path "Knowledge/Seed/示例新笔记.md" --reviewed --verified-private
```

两个 flag 只是声明 AI 已实际核实隐私授权和内容，不是工具验证结果，不能代替对私人目的地的实时检查。未核验时不调用。脚本拒绝原公开模板作为同步目的地、已暂存的其他文件、路径越界、非新 seed 和已有未推送/分叉提交；只提交单个审核过的新文件，并核实远端提交。任何异常停止，保留本地修改、交由用户处理。若使用 GitHub connector 直接创建新文件，则接口成功后核实远端即可，不需要重复本地推送。

可先执行 `python3 -B -m unittest discover -s tools -p 'test_*.py'`，Git 增强测试在临时本地仓库中检查冲突和隔离；无需任何 GitHub 账号，不连接实际远端。真实私有云环境/系统定时任务需要由每位用户完成授权后另验收。
