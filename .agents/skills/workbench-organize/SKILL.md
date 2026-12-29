---
name: workbench-organize
description: 用户明确要求整理 Inbox、提炼为新知识或修订旧笔记时使用。
---
# 整理
读取用户已选的非敏感 Inbox、确认来源，检索 Knowledge/ 同主题。原始材料不变。对新的完整知识形成摘要；已存在笔记、冲突/修订需要用户确认。只在允许维护的输入上使用 `inbox` 查看 digest，调用 `promote --inbox <路径> --digest <校验值> --title <标题> --body-file <摘要文件>`。若用户未允许自动维护但明确提出一次整理，可先提出写入新 seed 的确认，并按 Markdown 模板独占创建，引用笔记来源及路径，不改原始记录。不自动发布。若用户明确允许新非敏感 seed 即时推送、已验证目标 private 且内容安全，才可用 promote --sync-approved 添加审核标记，随后按 docs/sync.md 单文件执行；已有笔记不适用。
