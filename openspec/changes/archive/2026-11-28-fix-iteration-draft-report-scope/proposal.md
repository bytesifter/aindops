# Proposal

## Why

`and-iteration-draft` 的报告落点被标准写死为一个**不含迭代身份**的固定路径（`draft-standards.md` §五：`dev-notes/analysis/<YYYYMMDD>-iteration-draft/report.md`）。两个迭代在**同一天**各自起草时，两条并行分支写到同一路径——而各自的工作树都看不到对方，两边都判「路径不存在、无冲突」，冲突只在合并时以 **add/add** 显形。

2026-11-28 本仓实测（不是推演）：`feature/session-domain-closeout` 合并 master 时，唯一冲突即此路径——master 侧那份已在主干发布（`deploy-entry-family`，提交 `c02ce191`），我们的分支同名新增，`git status` 报 `AA dev-notes/analysis/20261127-iteration-draft/report.md`。

历史证明这不是偶发：2026-11-24 当天三个迭代并行起草，出现了三个**手工加后缀**的目录（`-entry-contract-convergence` / `-reclaim-chain-closure` / `-workitem-object-model`）——那个形态在当时只是临场约定，标准里没有，所以下一批无法预知、无法复用；2026-11-27 两批并行时没人再加后缀，于是撞成今天这处冲突。台账 F-165 已登记该问题（P1，评分 64），本次是把它的修复形态落定。

同一仓库里已有做对的写法可作对称证据：`dev-notes/analysis/<YYYYMMDD>-dispatch-<feat_dir>/report.md`（`2026-11-27` 三个 dispatch 报告同日并存、零碰撞）——**dispatch 报告带迭代段，iteration-draft 报告不带**，两者是同一类「每动作一报告」产物，缺的是同一条规则。

另一个要钉准的分层事实：**规范层本来就允许**。`norms/core/AGENTS-docs.md` §1.8 的 analysis 落点是 `<YYYYMMDD>-<主题>/`，主题为自由段；写死「主题 = iteration-draft」的是 skill 自己的标准。所以本 change 修的是 skill 标准，不需要动规范正文。

## What Changes

- **报告落点带迭代身份**（`draft-standards.md` §五）：改为 `dev-notes/analysis/<YYYYMMDD>-iteration-draft-<feat_dir>/report.md`，与 dispatch 报告命名族对齐（`<YYYYMMDD>-<动作>-<feat_dir>`），并与 2026-11-24 的三个手工后缀实例形态一致。
- **唯一性约束成文**：同日多迭代并行时，路径因含 `feat_dir` 天然互异；[禁止] 以「目标路径当前是否已存在」作命名判据（并行分支互相不可见，该判据必然失效）。
- **报告自证身份**：报告头部 [必须] 写迭代名（`feat_dir` + 页脚批次 / change 清单指针），使新旧目录名都能自解释。
- **SKILL.md 同步**：`and-iteration-draft/SKILL.md` 义务段的「冲突报告」路径表述与该标准同值（该文件已声明「报告落点 [必须] 运行时引用 draft-standards」，此处仅消除内嵌路径的第二写法）。
- **存量不回改**：6 个短名目录（`20261121` / `20261122` / `20261123` / `20261125` / `20261126` / `20261127`）为冻结产物，[禁止] 改名；新规则前向生效。master 侧那份 `20261127-iteration-draft` 同理不动。
- **台账承接**：关闭 F-165，依据 = 本 change 交付的落点规则与唯一性约束。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9），本次为 skill 内部行为标准与落点规则的变更，无 spec 级行为声明；`.openspec.yaml` 置 `skip_specs: true`。

## Impact

- `skills/and-iteration-draft/references/draft-standards.md`（§五 报告落点 + 唯一性约束 + 自证身份行；页脚版本）
- `skills/and-iteration-draft/SKILL.md`（义务段路径表述；frontmatter 版本）
- 台账承接：F-165

## 上游引用

- analysis 落点与实例粒度：`norms/core/AGENTS-docs.md` §1.8（`dev-notes/analysis/<YYYYMMDD>-<主题>/report.md`，主题为自由段）
- 现状条款：`skills/and-iteration-draft/references/draft-standards.md` §五（本 change 的修改对象）
- 对称先例：`dev-notes/analysis/20261127-dispatch-{align-declaration-surface,closeout-gate-shortcut,session-domain-closeout}/report.md`（同日三份并存）
- 手工后缀先例：`dev-notes/analysis/20261124-iteration-draft-{entry-contract-convergence,reclaim-chain-closure,workitem-object-model}/report.md`
- 冲突实证：本分支合并 master 时的 `AA dev-notes/analysis/20261127-iteration-draft/report.md`（master 侧 `c02ce191`）
- 台账承接：F-165（P1 / 64）

## 触碰路径

```text
skills/and-iteration-draft/references/draft-standards.md
skills/and-iteration-draft/SKILL.md
```
