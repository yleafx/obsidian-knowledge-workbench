# 一个主分支，两个版本维度

- main 为最新稳定版；标签与 Releases（v1.0.0、v2.0.0、v2.1.0）发布可下载版本。
- 语义版本表示软件功能，schema_version 表示知识目录/元数据格式。schema 迁移涉及用户内容必须另行确认。
- 发行版维护 `workbench-release.json`，列出模板管理文件 SHA-256 与已知 V1 基线。初始化记录 `.workbench/installed.json` 中实际安装过的文件哈希。
- `workbench-upgrade-<version>.zip` 仅包含受管理文件与清单，不包括 Knowledge、Inbox、Resources、同步配置、凭证、私人数据或插件可执行包。核对发布页的 SHA-256。用户自己的 Git 历史、ZIP 或已有同步 vault 无需与模板共享 Git 历史。

## 用户执行
1. 备份现有库，下载发布者提供的升级 ZIP。若不含当前工具，请在另一目录解压新版完整模板（不要覆盖原 vault）。
2. 用新版工具从独立目录指向原 vault:
   ```bash
   python3 /path/to/template/tools/workbench.py --vault /path/to/vault upgrade --bundle /path/to/workbench-upgrade-2.0.0.zip
   ```
3. 检查 JSON 分类（new/current/update/conflict），new 表示缺失，update 表示未改动的已安装/V1 基线；conflict 说明个性化内容保留，retired_preserved 表示退役文件不删除。
4. 确认后加 --apply，仅新增或更新安全模板文件。冲突保留并报告，版本标记有 pending_version 时不是完全升级成功。初始化不会改已有同步选择。
5. 运行 doctor、search、重新 preview。若需要恢复，从自己的备份恢复指定文件，不 reset 任何用户笔记。

发生未知 schema、版本降级、ZIP 路径越界/校验不符时停止。不要从非可信来源下载或执行升级包。

## 发布者
在**干净公开模板**源码中运行 `python3 tools/build_release.py --version 2.0.0`；生成清单和本地 dist 升级包及 SHA-256。先测试，不自动推送、打标签或发布。
