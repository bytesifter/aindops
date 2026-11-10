# 集成收口报告 20261110-173513

- 时间：2026-11-10 17:35:13
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：M（`D:/code/andops`，master 分支）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：references/integration-standards.md v2.8

## 要点（先看这里）

- 本轮合并 1 个分支（add-g3-reverify-guidance），未合并 1 个（feature/hidden-harbor-rescue 门禁未过）。
- 归档 1 个 change（add-g3-reverify-guidance）；收口提交与发布待本轮末步执行。
- 需要你处理：无（分支派生对象回收有 1 项残留待兜底，见合并小节尾说明段）。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/add-g3-reverify-guidance | 2026.11.10-add-g3-reverify-guidance | add-g3-reverify-guidance | unit | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff) | 成功（分支 origin 同步，合并零冲突） |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出，判据见 AGENTS-docs.md §1.8）+ **分支绑定基数**（`branch_binding` 判定块，判据见 AGENTS-openspec.md §六「幂等键与绑定判定」）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；无计划即阻断（未表态 = 未豁免）。**唯一例外**：纯文档豁免成立（页脚声明 `**形态**：纯文档` + 机械复核本轮 diff ⊆ 白名单通过，判据 AGENTS-docs.md §1.8「纯文档迭代豁免」）→ G3 判 `not_applicable`（计划表态列记「纯文档豁免」，声明与复核结论 `pure_doc` 留痕本行）。
- 三件套列取值与 `docs_triad` 输出字段一一对应（`ok` / `missing` / `unfilled` / `structure` / `template-broken` / `broken` / `exempt`（纯文档豁免成立，全字段同值）；R=requirements / D=design / T=test-plan / 互引=cross_refs），任一非 `ok` / `exempt` 即门禁未过。
- 证据寻址：按 `summary.json` 的 `code_fingerprint` 在「迭代内 `dev-notes/feature/<迭代>/test-reports/latest/**` ∪ 根 `dev-notes/test-reports/*/latest/**`」定位，目录名只是组织标签；采信来源见判定输出的 `evidence_source`。
- 门禁未过 → 不合并，原因记入「未合并（原因）」。

门禁实测（`worktree_merge_check.py --dir <feature worktree> --branch feature/add-g3-reverify-guidance --change add-g3-reverify-guidance`）：`allowed=true`、`reasons=[]`、`per_layer` = unit `pass` / systest `skipped` / e2e `skipped`（后两层计划表态 `not_needed` 且理由非空 = 显式豁免）、`per_check` shell-syntax `pass`、`branch_binding` status=`ok` count=1、`task_completeness` 13/13、`pure_doc` review=`not_declared`（本迭代含引擎代码，纯文档豁免不适用）。证据来源 `evidence_source` = `unit/andops` 与 `unit/cli`，均解析到迭代 `2026.11.10-add-g3-reverify-guidance`，`code_fingerprint` = `9b1f1e6b…`。

AI 门禁层复核（叠加于机械判定之上）：三份 `summary.json` 均由入口收集方从 junit / Job 结果派生（carrier=`shared-runner`），计数桶齐备（andops 338/338、cli 98 通过 + 2 跳过 + 0 失败），`timestamp` 与入口 Job 时间线一致，未见形状与声明面矛盾 → 复核放行。

合并小节尾说明段（分支派生对象回收，一并记此）：

- 目标机工作树：**未移除（残留）**——`~/.andops/worktrees/andops/feature/add-g3-reverify-guidance` 存在未跟踪目录 `dev-notes/feature/2026.11.10-add-g3-reverify-guidance/test-reports/`，不满足 safety-redlines §三 判据①（无未跟踪文件）；未执行 `git worktree remove`（[禁止] `--force`）。其中 `latest/**` 与 master 入库版本逐文件内容一致（仅 CRLF 换行差异，可由 git 还原），`runs/**` 原始件已回传入库（见 T2 证据提交），残留交 `and-env-tidy` 兜底。
- 本地工作树：`DELETE /api/worktree`（`force:false`）返回失败；核查为「空壳残留」——git 注册已移除、目录已空，但目录节点被其他进程占用无法清空（`[System.IO.Directory]::Delete` 报被占用）。目录保留 + 记原因，OpenCode 记录待回收（重启后回收），交 `and-env-tidy` 兜底。
- 本地分支：`git branch --unset-upstream feature/add-g3-reverify-guidance` 后 `git branch -d` 删除成功（`-d` 把关通过 = 已并入 master），无 `-D` / `--force`。
- ns + 镜像 tag：经标准入口 `recycle --env test --branch feature/add-g3-reverify-guidance` 回收（零工作负载项目，无应用镜像 tag），结果见「master 集成验证结果」所在轮次末步说明。

T2 追加（删除终态四项核查，写于回收动作之后）：git 注册 —— `git worktree list` 已不含该目录（已移除）；目录内容 —— 空（0 项）；目录节点 —— 仍存在（被进程占用，无法清空）；OpenCode 记录 —— 经 `GET /api/worktree` 复核仍含该目录（待回收）。本地分支 —— `git branch --list 'feature/*'` 已不含该分支（已删）。判据：safety-redlines §三「删除终态四项核查」，空壳残留 + 记录待回收 → 保留、记原因、交 `and-env-tidy` 兜底。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.10-add-g3-reverify-guidance | 全覆盖 | 对齐 | R-1~R-6 各有 design D1–D7 决策锚承接（R-1↔D1/D2、R-2↔D4、R-3↔D5、R-4↔D3、R-5/R-6↔D7）；needed 层仅 unit，R-1~R-4 直接锚 unit 通过标准，R-5/R-6 以契约守卫与 docstring 核对兜底；准出后复判时刻三件套仍齐备、无删文档窗口 |

- 机械齐备（`docs_triad` 全 `ok`）通过后由 AI 逐迭代判定并留痕（语义判据见 AGENTS-docs.md §1.8），与门禁同刻填实；不对齐即门禁未过，不合并。纯文档豁免迭代（三件套全 `exempt`）无三件套可对齐，本表结论记「豁免」。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-g3-reverify-guidance | 过(unit) | 已归档（`openspec archive add-g3-reverify-guidance -y` → archive/2026-11-10-add-g3-reverify-guidance） | 不适用（change `.openspec.yaml` 自带 `skip_specs: true`，无 `specs/` delta） | 是 |

- 归档先于收口提交执行；归档产物随收口提交（**仅本次产物路径**）入库。`openspec archive` 报错 → 记「异常」，停下。

归档资格【合并后复判】：关联分支 `feature/add-g3-reverify-guidance` 本轮刚并入 master → 资格成立；change 任务 13/13 完成（无未完成任务，无需人工放行判定）。delta 目标 capability 退役裁定不适用（本 change 无 spec delta）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: add-g3-reverify-guidance master 收口` | 成功 | T1 结构提交：归档产物随此提交入库；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261110-173513` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + 报告骨架）；HEAD 领先 `origin/master` → 发布；两者解耦，in-progress change 不门控。
- 本轮工作区改动经核对仅限本次产物：归档迁移（`openspec/changes/add-g3-reverify-guidance` → `archive/2026-11-10-add-g3-reverify-guidance`）+ 证据回传（迭代 `test-reports/runs/**`，随 T2 证据提交）+ 本报告骨架；无他人代码改动、无历史滞留实现。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | base clone `~/.andops/repos/andops.git` → `fetch origin` → master worktree ff 到 `801471d`；就绪读面 `check --json` = `{"overall":"pass"}`；`up --env test --branch master` 幂等确保 ns `andops-master`（零工作负载）；`warm` 不适用（入口未暴露该动词） |
| unit | 已执行 | andops `status=pass` 338 用例全通过（failed 0 / errors 0）；cli `status=pass` 98 通过 + 2 跳过 + 0 失败；carrier=`shared-runner` |
| integration（系统内） | 已执行 | systest/andops `status=pass`，28 用例全通过（failed 0 / errors 0）；carrier=`shared-runner` |
| e2e | 已执行 | `status=pass`；部署域全动词演练自闭环（build → up → check → smoke → recycle×2 → entry-contract） |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，三层全跑（见 `integration-standards.md` §九）；失败**不阻断收口**，仅出报告驱动新迭代。T1 骨架四行固定 `未执行(待 T2)`，T2 验证后填空。

T2 追加（证据与回收结果）：三层证据同一 `code_fingerprint` = `4246407e…`（待验证 master 代码树），落 `dev-notes/governance/20261110-173513/evidence/`（`unit/andops`、`unit/cli`、`systest/andops`、`e2e/`），目标机原始留档经 `evidence/runs/<时间戳>-4246407/` 回传入库（[禁止] 只留目标机）；层序 `unit < build < up < systest < e2e` 全满足，无失败停止点。分支派生对象回收结果补齐：ns + 镜像 tag 经入口 `recycle --env test --branch feature/add-g3-reverify-guidance` → `已回收=1 已不存在=0 仍被引用=0 删除失败=0`，ns `andops-feature-add-g3-reverify-guidance` 删除并复核消失（零工作负载项目无应用镜像 tag）。

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，三层全跑（见 `integration-standards.md` §九）；失败**不阻断收口**，仅出报告驱动新迭代。T1 骨架四行固定 `未执行(待 T2)`，T2 验证后填空。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/hidden-harbor-rescue | 迭代解析失败（missing，无 `dev-notes/feature/*-hidden-harbor-rescue/`） | define-audience-faces-converge-templates（另携带 hidden-harbor-rescue） | 无计划 = 未表态 | 迭代解析失败（missing）——门禁 fail-closed；分支绑定违规（携带 2 个 change：define-audience-faces-converge-templates, hidden-harbor-rescue）——fail-closed，拆分后重评；三件套全 missing；任务 0/21 未完成（change in-progress） |

未合并（原因）小节尾说明段：`feature/hidden-harbor-rescue`（ahead master 2 / behind 41）是一份「游离副本固化」快照，其携带的 `define-audience-faces-converge-templates` 在 master 侧已归档（`openspec/changes/archive/2026-11-09-define-audience-faces-converge-templates`）；本 skill 不复用该快照做增量合并，取舍与拆分归后续迭代。其余未合并分支（`feature/add-host-clean-skill` / `feature/extract-verification-pipeline-contract` / `feature/add-dsh-target` 等）均 `merged_to_master=true`，不属本轮待合并对象，git 状态类残留由看管链自愈，按标准不列为未合并原因。

## 异常

| 停止点 | 原因 |
|--------|------|
| 分支派生对象回收 | 本地工作树 `DELETE /api/worktree` 返回失败（空壳残留：目录节点被进程占用）；目标机工作树因未跟踪证据目录未移除。均按红线保留 + 记原因，交 `and-env-tidy` 兜底，不阻断收口 |

## 图例

- 短把手：M = `D:/code/andops`（master worktree 完整路径）。
