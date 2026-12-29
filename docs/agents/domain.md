# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- **`GLOSSARY.md`** at the repo root, or
- **`GLOSSARY-MAP.md`** at the repo root if it exists: it points at one `GLOSSARY.md` per context. Read each one relevant to the topic.
- **`docs/adr/`**: read ADRs that touch the area you're about to work in. In multi-context repos, also check `src/<context>/docs/adr/` for context-scoped decisions.

If any of these files don't exist, **proceed silently**. Don't flag their absence; don't suggest creating them upfront. The `/domain-modeling` skill (reached via `/grill-with-docs` and `/improve-codebase-architecture`) creates them lazily when terms or decisions actually get resolved.

## File structure

This repo is single-context:

```
E:\jin\netclass\
├── GLOSSARY.md          ← 已建（题干指纹/卷名 key/判分文本等）
├── docs\adr\            ← 0001-xxx.md 递增编号
├── docs\agents\         ← 本目录：技能读取的配置
├── app.py               ← Flask 入口
└── data\                ← SQLite 数据库
```

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in `GLOSSARY.md`. Don't drift to synonyms the glossary explicitly avoids.

If the concept you need isn't in the glossary yet, that's a signal: either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

## Flag ADR conflicts

If your output contradicts an existing ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-0007 (event-sourced orders), but worth reopening because…_

## 本项目备注

- 项目里已有三份业务文档，**不是**术语表，读它们是为了理解规则，不要当成 `GLOSSARY.md`：
  - `解析规则.md`（试卷解析主规则，约 300 KB）
  - `题库检测规则.MD`（质检规则）
  - `使用说明.md`（站长/老师操作说明）
- 领域词大概率集中在「题目 / 题组 / 试卷 / 版本 / 考点 / 解析门禁（quality gate）/ 兑换码 / 课时」。这些词一旦被 `/domain-modeling` 敲定，写进根目录 `GLOSSARY.md`。
- 根目录那些 `_fx_*`、`_cm3_*`、`_ans_*` 脚本是一次性排障脚本，不是模块边界；讨论架构时不要把它们当作代码结构依据。