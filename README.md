# Obsidian Knowledge Workbench · Classic

一个可复用、隐私友好的传统 Obsidian 个人知识管理工作台模板。不需要 AI、模型 API、账号或定时任务。

如果希望由 AI 收录、检索和维护知识，请使用 [AI-first V2（main）](https://github.com/yleafx/obsidian-knowledge-workbench/tree/main)。

本版在 Obsidian 中手动记录、整理、勾选阅读候选与维护笔记。

它把知识生命周期组织为：

```
Inbox → Seed → Growing → Evergreen → Archive
```

首页包含：

- 知识库概览与知识健康度
- 基于 frontmatter 日期的年度活跃热力图
- 阅读候选预览与快捷完成
- Inbox、Seed、Growing、Evergreen 进化队列
- 可复用的工作台视觉样式

## 快速开始

1. 下载 [Classic ZIP](https://github.com/yleafx/obsidian-knowledge-workbench/archive/refs/heads/classic.zip)，或运行 `git clone --branch classic --single-branch https://github.com/yleafx/obsidian-knowledge-workbench.git`。
2. 用 Obsidian 打开仓库根目录。
3. 首次打开时确认信任此仓库并允许社区插件。
4. Homepage 插件会自动打开 `Home.md`。

核心可视化所需社区插件和 Minimal 主题已包含在仓库中；Style Settings 可选，需从官方社区插件目录自行安装。建议 Obsidian 1.12.2+。不启用插件也能访问 Markdown 笔记，但动态看板不会渲染。

核心依赖：

- Dataview
- Homepage
- Heatmap Calendar
- Minimal Theme Settings
- Style Settings（可选，不随仓库分发）

## 笔记元数据

工作台优先读取 `updated`、`created`、`date`，避免文件迁移或批量编辑造成的 `file.mtime` 污染。

推荐 frontmatter：

```yaml
---
title: 示例标题
status: growing
created: 2026-07-10
updated: 2026-07-10
---
```

支持的 `status`：

- `inbox`
- `seed`
- `growing`
- `evergreen`
- `archive`

## 隐私说明

这个仓库只包含工作台、样式、必要配置和示例内容，不包含原作者的私人笔记。

## 内置依赖

仓库包含以下插件安装包和必要设置（Style Settings 仅保留配置）：

- Dataview
- Homepage
- Heatmap Calendar
- Minimal Theme Settings
- Style Settings（可选，不随仓库分发）

仓库同时包含 Minimal 主题本体。`tools/install-obsidian-plugins.py` 保留为插件损坏时的修复工具，或需要主动刷新插件版本时使用。

## License

本项目 MIT，第三方资产遵循各自许可证，详见 [第三方依赖说明](third_party/NOTICE.md)。
