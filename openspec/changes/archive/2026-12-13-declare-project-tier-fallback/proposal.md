# Proposal

## Why

项目层特例通道在「项目未建 `norms/project/`」时缺落点：体系规定项目特例 [必须] 显式声明写入项目 `norms/project/`（`norms/core/norm-ownership-contract.md` :22 / :35），缺目录按「未声明」处理（:44；根 `AGENTS.md` §2.2 同口径）；而团队层仅 `norms/team/AGENTS-article.md` §2.2 为「存量豁免」提供 `articles/README.md` 兜底（:71），新增项目级约定（如引用记法变体、简称约定）无处合法落笔——塞进规划文档在语义上不构成「项目层声明」，会被归属审计判错层。myllm-example 即现状实例：无 `norms/project/`，写作公式写在 `articles/README.md`，16 篇 `aNN-` 文件名无豁免声明每轮报 warning（台账 F-209；F-207 记法变体声明的处置分支亦以此为前提）。

## What Changes

- 新增「项目层暂落点」条款（裁决案 A）：项目未建 `norms/project/` 时，新增项目级约定的暂落点 = 项目根 `AGENTS.md` 的「项目约定」标注段或项目规划文档，[必须] 带「待迁入 `norms/project/`」标注。
- 连带修机械语义三处（实施主体，逐处展开见 design）：
  - `norms/core/norm-ownership-contract.md`：新增暂落点条款；§四基址树「缺目录按『未声明』」增补「有标注暂落点时按『待迁入（暂落 <位置>）』记账，不再静默未声明」；与 :48「[禁止] 把团队层或项目层内容并进指针文件」的张力消解写清楚（根 `AGENTS.md` §2.2 :63 本就给根文件「项目自己的约定与声明」席位；条款边界 = 暂落内容以显式标注段承载，路由表位格不扩，建目录后迁移）。
  - 根 `AGENTS.md` §2.2 项目层加载条件：「缺目录按『未声明』处理」同步补「有标注暂落点时按待迁入加载」。
  - 归属维度判定面：对「待迁入」标注形态由判错层降级为提示记账（实际落点探查结论见 design——`aind-norm-audit` 已退役，判定面保真迁移至 `skills/aind-project-audit/references/norm-face.md` N1）。
- 附带收益（本 change 不实施，仅留指针）：暂落点落地后，myllm-example 可一次落「`aNN-` 文件名存量豁免清单」（`norms/team/AGENTS-article.md` §2.2 :71 的 README 兜底先例与通用暂落点条款兼容，`AGENTS-article.md` 正文本 change 不改，兼容性核对进 tasks）。

## Capabilities

### New Capabilities

（无。本仓 `openspec/` 仅作变更工作台不设 specs——`AGENTS.md` §六.9；本 change 为规范正文与判定面的语义修订，无 spec 级行为面。`.openspec.yaml` 已设 `skip_specs: true`。）

### Modified Capabilities

（无——同上。）

## Impact

- 规范正文：`norms/core/norm-ownership-contract.md`（新增条款 + §四基址树增补；改后跑 `sync_core_snapshot.py` 同步 `skills/_shared/references/` 快照并过 `check_core_snapshot`）；根 `AGENTS.md`（§2.2 加载条件一行增补 + 元数据 bump）。
- 判定面：`skills/aind-project-audit/references/norm-face.md` N1「归属与加载」（原 `aind-norm-audit` ①归属维度，2026-12-11 随 skill 退役保真迁移至此，判定口径不变）——对「待迁入」标注形态降级为提示。
- 校验回归面：`check_norms` / `check_core_snapshot` / `check_norm_map` rc=0；`aind-norm-audit` 归属维度对样例（暂落点标注形态）跑一轮确认降级生效。
- 不涉及：代码、`norms/team/AGENTS-article.md` 正文改写、`norms/agents-defaults.yaml` 取值面。
