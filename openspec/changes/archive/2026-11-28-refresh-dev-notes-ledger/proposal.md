# Proposal

## Why

`dev-notes/README.md` 仍把已退役的「页脚 `**分支**`」当迭代身份权威，与声明制规范相反，且同一文件内并存两套身份口径：

- `:29` 标题即「身份与形态权威是页脚，不是目录名」，`:34` 页脚示例写 `**分支**：<分支全 ref>`，`:39` 明写「`**分支**` 是迭代身份的唯一权威」，`:47` 布局树注释仍列 `页脚 **分支** / **批次**`；
- 而 `norms/core/AGENTS-docs.md:144` 的声明制已规定：迭代身份 [必须] 由页脚 `**批次**` + `**change 清单**` 声明，`**分支**` 行**已删除**、不再作为身份锚（存量旧行读入忽略、不回改）；
- 同一文件 `:20` 又写「一次迭代（worktree = 分支 = feature）对应一个目录」，与「迭代与 worktree / 分支多对多、无绑定」的现行口径相反（该处为台账 F-153 登记时遗漏的一处，F-153 只登记了 `agents-defaults.yaml` / `AGENTS-docs.md` / `AGENTS-test.md` / `config.yaml`）。

后果：新建迭代按 README 抄页脚，必然写出规范外字段（本轮已有实证：迭代页脚写入 `**分支**` 行）；入口侧的声明制解析与文档口径相反，读者按 README 无法解释入口行为。

## What Changes

- `:29-40` 身份节改写为声明制口径：身份 = 页脚 `**批次**` + `**change 清单**`；`**分支**` 行不再是身份锚（旧行读入忽略）；保留「目录名只是投影、解析先走目录名后缀快路径」的既有说明。
- `:34` 页脚示例与 `:39` 「唯一权威」句同步改写，补 `**形态**` / `**内容面**` 可选行（判据指 `AGENTS-docs.md` §1.8）。
- `:47` 布局树注释的页脚字段列表同上刷新。
- `:20` 的「worktree = 分支 = feature」恒等式改为「迭代与 worktree / 分支无绑定、多对多」；同批把该遗漏并入 F-153 同族收口，避免同一文件被两轮改动分别触碰。
- 仅改 `dev-notes/README.md`；不改 `norms/` 正文（声明制权威条文已是现状）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无——纯文档口径对齐，行为与判据不变）

## Impact

- `dev-notes/README.md`（身份节 / 布局树注释 / 恒等式句）
- 台账承接：F-10（`refresh-dev-notes-ledger`）；关联 F-153（遗漏处合并：本 change 只改 README 一处，`norms/` 三处仍归 F-153 的承接批）
- 无代码 / 规范正文改动，无测试面

## 上游引用

- 声明制权威：`norms/core/AGENTS-docs.md` §1.8（迭代身份权威 / 布局 / 纯文档豁免 / 内容面）
- 多对多关系与门禁判据：`norms/flow/AGENTS-openspec.md` §六（迭代与 change 的关系）
- 台账口径（本 README 属 dev-notes 总账）：`dev-notes/README.md` 自身与 `norms/core/AGENTS-docs.md` §1.8「常驻台账页」条
- 先例：`scope-iteration-gates`（迭代面收窄）、F-153（同族的规范侧残留）

## 触碰路径

```text
dev-notes/README.md
```
