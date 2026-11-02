# Design

## Context

动机见 `proposal.md` 的 Why。这里只记约束与现状事实。

- 门禁是**纯标准库单文件**引擎（`skills/_shared/worktree_merge_check.py`，616 行），同一份文件同时被两个 skill 消费：`and-feature-qualify`（前置门禁的 `--completeness-only`）与 `and-feature-admit`（G3 判定）。
- 证据的机器读面只有 `summary.json`，且它**已经在记 `code_fingerprint`**（`AGENTS-test.md` §3.2 要求「排除证据目录自身」的整树 sha256）。也就是说「这份证据属于哪一棵代码树」这个事实一直是完整的，只是判定时没被用来寻址。
- 证据落点由入口 `deploy/deploy.sh` 的 `feat_dir()` 派生：`feature/<x>` → `<x>`（剥前缀、斜杠转连字符）。其注释明确写着「= change 名」，即把「分支名 = change 名」当作事实而非约定。
- 门禁按 `--change` 读取 `dev-notes/test-plans/<feature>/` 与 `dev-notes/test-reports/<feature>/latest/`。
- 现有测试 39 例（`skills/_shared/tests/test_worktree_merge_check.py`），其中证据目录约定与档位相关的用例占多数；`tier` 字段只在该模块与其测试中出现，无第三方消费者。
- 「档位」在本仓有两套同名含义：门禁档位（tier 1/2）与执行档位（`profile`：delivery / demo），共 20 个文件引用。

## Goals / Non-Goals

**Goals:**

- 让「证据属于哪棵树」只由 `code_fingerprint` 判定，目录名不再参与任何判定分支。
- 让「本轮测哪几层」只由计划的机器读表态段决定，不再存在第二套隐式豁免通道。
- 判定结果对「为何通过 / 为何阻断」给出可直接定位的信息（采信了哪份证据、缺哪一层的哪一单位）。

**Non-Goals:**

- 不改证据字段体例、不改 `test_units` / `carrier` 声明面、不改入口 `test` 动词、不改证据落点目录结构。
- 不迁移存量证据目录、不回改历史 change 的 `.openspec.yaml`。
- 不引入 `.openspec.yaml` 新键。
- 不处理 `sweep-norm-topic-authority-residue` 分支的规范冲突。

## Decisions

### D1 证据寻址：按「层 × 单位」在 `*/latest/**` 内按指纹解析

判定不再从一个固定目录读书，而是对每个需要证据的「层 × 单位」做一次解析：

```text
resolve(layer, unit, fp) -> Path | None
  glob: dev-notes/test-reports/*/latest/<layer>/<unit>/summary.json   # e2e 时 unit 省略，路径为 */latest/e2e/summary.json
  过滤: 文件可解析 且 code_fingerprint == fp
  选择: 命中集合按完整路径字符串排序，取第一个
```

- 解析不到的层/单位 → 该层 `missing`，理由写明指纹前 7 位与「已扫描 N 个 feature 目录」，使诊断不必二次排查。
- 采信结果记入输出 `evidence_source`（`{"unit/andops": "<feature 目录名>", "e2e": ...}`），补回可追溯性。

**为什么不把证据整体当一个目录解析**（要求同一目录内所有单位齐备）：一次复跑可能只重跑了某个单位，逐单位解析能采信分处不同目录、但属于同一棵树的有效证据，且语义更简单——「这个单位这棵树有 pass 证据吗」。

**备选与否决**：

| 备选 | 否决理由 |
|------|----------|
| 双键（新增 `--evidence-key`，默认取分支 slug） | 只是把「名对上」从 change 名换成分支名，同一类缺陷仍在；且引入调用方必须记得传的第二个键 |
| 运维层复制证据（当前权宜做法） | 不治本；每出现多 change 分支就要人工复制，且同一轮证据存三份 |
| 一分支只载一个 change（流程纪律） | 用纪律掩盖工具缺陷；本仓当前 3 个 change 已同处一分支，且拆分成本远高于修门禁 |

### D2 计划键保持 change 名

计划是**事前承诺**，承诺的主体是 change，不是分支；且门禁本来就是 per-change 被调用（admit 对分支携带的每个 change 各判一次）。因此计划按 `--change` 取，与现状一致，只在 `AGENTS-test.md` §3.1 把 `<feature>` 口径写成「change 名」，闭合现在悬空的定义。

### D3 删除门禁档位，计划成为唯一通道

```text
无计划                                   -> 阻断（未表态 = 未豁免）
计划三层全 not_needed（各带非空理由）    -> 放行（等价原档位 1）
计划某层 needed                          -> 按 test_units 义务单位逐一对账
表态段畸形                                -> 全层 fail（fail-closed，现状不变）
```

删 `has_code_tasks()`、删输出 `tier`。理由：档位是「未表态 = 未豁免，从严」这条原则的**唯一例外**——它允许一个 change 什么都不说就跳过测试。修法应当是拿掉这条隐式通道，而不是再开一条显式通道（如 `skip_tests`）。

**备选与否决**：

| 备选 | 否决理由 |
|------|----------|
| `.openspec.yaml` 加 `skip_tests: true` | 引入第三个豁免开关（已有 `skip_specs`），且仍是「声明免测」而非「声明测什么」；文档型 change 只需一行但概念多一个 |
| tasks 任务行加结构化标记（`[实现]` 前缀） | 把散文归类换成结构化归类，仍是用作者对任务的描述去推断「改动性质」，而作者本可以直接表态层；且改动全部现存 tasks 体例，召回成本高 |
| 保留档位、只把判据从关键词换成「diff 是否触达代码」 | 一条分支多 change 时无 change→文件的机械归属，判据不可实现 |

### D4 `AGENTS-openspec.md` §二「三类任务关键词归类」保留但降级

该归类另有消费方：同文件钩子表要求「三类任务各至少一项」（tasks.md 创建后 / 开始实施前两处检查）。删除会让这两条钩子不可判定。因此保留规则，只增加一句：它**不得**充当「是否需要测试」的判据（需测判据的唯一权威是计划表态段）。

### D5 只扫 `latest/`，多命中按路径排序取第一

`runs/` 是每次执行的留档，可能同时残留多个指纹；`latest/` 是「当前面」。限定只扫 `*/latest/**` 既省扫描量又符合语义。同指纹多命中（同一棵树跑过两次、或不同分支内容相同）在语义上是**同一个被测对象**，任一命中均有效——按路径排序取第一只为结果确定，不是价值判断。

### D6 输出契约演进

```diff
- { allowed, tier, reasons[], per_layer, task_completeness }
+ { allowed, reasons[], per_layer, task_completeness, evidence_source, plan_source }
```

`allowed` / `reasons` / `per_layer` / `task_completeness` 语义不变。消费者全是同仓 skill 文案（`integration-standards.md` §三、`SKILL.md` 门禁行、收口报告骨架），与实现同批修改，故 BREAKING 在一次改动内闭合。`--change` 语义收窄为「定位计划与 change 目录」。

### D7 存量证据不迁移

证据字段未变，故旧证据在新门禁下仍可被指纹命中；目录名保留原样（它现在只是标签）。这条决定了迁移成本为零，也决定了本 change 合并后**不会**让任何已有证据失效。

## Risks / Trade-offs

- [扫描成本随 feature 目录数线性增长] → 只扫 `*/latest/**`（当前约 100 个目录、数百份 `summary.json`）；实现时测量单次判定耗时并记入证据报告，若超过 1 秒则加「先按 `latest` 下 summary.json 的指纹建索引后再过滤」的缓存层。
- [多命中导致同层取到不同目录] → 路径排序保证确定性；`evidence_source` 明示采信来源，人可复核。
- [跨分支同指纹被采信] → **这是设计意图而非风险**：指纹相同即代码树逐字节相同，即同一个被测对象。
- [档位删除后，在途 change 全部需要计划] → 迁移计划里逐条列出；不批量回填历史 change（已归档的不受影响）。
- [规范分发到目标项目的 BREAKING] → 规范与 skill 同批改；目标项目若自建脚本读 `tier` 会失效，已在 `proposal.md` Impact 记录。
- [「无计划即阻断」放大准出摩擦] → 文档型 change 的计划只需表态段三行 `not_needed` + 理由；实现时在 `AGENTS-test.md` §3.1 给出该写法，避免作者每次重新推导体例。

## Migration Plan

1. **实现与单测**在同一条 feature 分支完成（本 change 自身分支名与 change 名一致，故旧门禁下零摩擦）。
2. **自证**：本 change 改代码 → 按新语义需计划三层 `needed`；该计划在 apply 阶段与实现同批产出，用旧门禁完成准出，合并后新门禁生效。
3. **切换**：合并入 `master` 后，`and-feature-admit` / `and-feature-qualify` 下一次运行即用新语义。在途 change（`add-host-govern-skill` / `add-host-clean-file-sweep` / `tune-host-govern-thresholds` / `add-owner-gate-for-environment-destructive-ops`）各自补计划后重走准入。
4. **回滚**：改动集中在单模块 + 单测试文件 + 三处规范文本，`git revert` 即可；无数据迁移、无协议版本变更、无外部依赖。

## Open Questions

- 无。
