# 集成收口报告 20261111-133150

- 时间：2026-11-11 13:31:50
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：M（`D:/code/andops`，master 分支）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：references/integration-standards.md v2.8

## 要点（先看这里）

- 本轮**未合并、未归档**：准入前置未满足——声明面分裂（`.opencode/andops.yaml` 与 `.dsh/andops.yaml` 并存），按你的选择以 `.dsh` 为唯一声明面；迁移触及入口与引擎的 `.opencode` 硬编码，属新一轮 change，不是配置层文件搬运。
- 门禁实测：`feature/record-known-issues` 机械门禁 `allowed=true`（三层全 `not_needed` 且理由非空、静态检查 `pass`）；`feature/hidden-harbor-rescue` 门禁未过（无迭代声明 + 孤儿 change）。
- 需要你处理：先立项完成 `.dsh` 声明面迁移（或改回 `.opencode` 单面）后重跑本 skill；master 本轮前已领先 `origin/master` 21 提交，未进入发布阶段。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/record-known-issues | 2026.11.11-record-known-issues | record-known-issues, backfill-known-issues | 全 not_needed（unit / systest / e2e 各带非空理由） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（`allowed=true`） | 未合并（前置暂停：声明面分裂） | 未推送（无合并） |
| feature/hidden-harbor-rescue | 无（`missing`） | define-audience-faces-converge-templates（孤儿） | 无计划（未表态） | 迭代=missing / R=missing / D=missing / T=missing / 互引=missing | 未过（7 项 `reasons`） | 未合并 | — |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出，判据见 AGENTS-docs.md §1.8）+ **迭代 ↔ change 双向一致**（`iteration_binding` 判定块，判据见 AGENTS-openspec.md §六「迭代与 change 的关系」）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；无计划即阻断（未表态 = 未豁免）。**唯一例外**：纯文档豁免成立（页脚声明 `**形态**：纯文档` + 机械复核本轮 diff ⊆ 白名单通过，判据 AGENTS-docs.md §1.8「纯文档迭代豁免」）→ G3 判 `not_applicable`（计划表态列记「纯文档豁免」，声明与复核结论 `pure_doc` 留痕本行）。
- 三件套列取值与 `docs_triad` 输出字段一一对应（`ok` / `missing` / `unfilled` / `structure` / `template-broken` / `broken` / `exempt`（纯文档豁免成立，全字段同值）；R=requirements / D=design / T=test-plan / 互引=cross_refs），任一非 `ok` / `exempt` 即门禁未过。
- 证据寻址：按 `summary.json` 的 `code_fingerprint` 在「迭代内 `dev-notes/feature/<迭代>/test-reports/latest/**` ∪ 根 `dev-notes/test-reports/*/latest/**`」定位，目录名只是组织标签；采信来源见判定输出的 `evidence_source`。
- 门禁未过 → 不合并，原因记入「未合并（原因）」。

门禁实测（`worktree_merge_check.py`，原始判定留档 `evidence/gate-*.json`）：

- `feature/record-known-issues`：`allowed=true`、`reasons=[]`、`per_layer` 三层均 `skipped`（表态段三层全 `not_needed` 且 `reason` 非空 = 显式豁免，命中「三层全 `not_needed` → 放行」等价出口）、`per_check` shell-syntax `pass`、`iteration_binding.status=ok`（`carried` 2 项 = `declared` 2 项、`orphans=[]`）、`docs_triad` 全 `ok`、`task_completeness` record-known-issues 12/12、backfill-known-issues 6/6、`pure_doc` `not_declared`（迭代含 `skills/` 改动，纯文档豁免不适用）、`reverify=null`。
- `feature/hidden-harbor-rescue`：`allowed=false`，`reasons` 7 项——孤儿 change（`define-audience-faces-converge-templates` 未被任何迭代清单声明）、unit / systest / e2e 证据缺失（指纹前缀 `31aabce` 无命中）、测试计划缺失（未表态）、无迭代声明、shell-syntax 证据指纹过期；`per_layer` 三层 `missing`；`docs_triad` 全 `missing`；`iteration_status=missing`；`reverify.master_ahead_commits=79`、`machine_pointer=101`。

AI 门禁层复核（叠加于机械判定之上）：

- `feature/record-known-issues`：三层均显式豁免、无激活层，故无 `summary.json` 可复核（证据面为空不是形状矛盾）；静态检查证据由入口收集方派生（`latest/checks/shell-syntax.json` + `runs/` 原始件齐备），`timestamp` 与迭代时间线一致 → 复核不阻断。
- 另发现一处文档内不一致（不阻断、记账）：迭代 `test-plan.md`「覆盖 R-1」写「`design.md` D2 行数（13）」，实际 change `openspec/changes/record-known-issues/design.md` D2 已随 `backfill-known-issues` 同步为 16 行；判据公式「`F-xx` 行数 = D2 行数」本身成立（roadmap 16 = change design 16），仅括注数字过期。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.11-record-known-issues | R-1 → D1/D2/D3；R-2 → D4；R-3 → D1/D3；无激活测试层，通过标准由静态检查 + 守卫套件承载 | 对齐 | 三条 R 均有技术决策承接（D5 明确不设机器读副本）；三层 `not_needed` 各有非空理由，与「仅改 docs / skill references、无运行时行为」一致；静态检查 shell-syntax 已兑现 `pass` |
| （feature/hidden-harbor-rescue） | — | 豁免 | 无迭代目录，三件套全 `missing`，无链可对齐 |

- 机械齐备通过后由 AI 逐迭代判定并留痕（语义判据见 AGENTS-docs.md §1.8），与门禁同刻填实；不对齐即门禁未过，不合并。纯文档豁免迭代（三件套全 `exempt`）无三件套可对齐，本表结论记「豁免」。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| record-known-issues | 过（三层全 not_needed） | 未归档（前置暂停） | 未执行 | 否（未进入收口） |
| backfill-known-issues | 过（三层全 not_needed） | 未归档（前置暂停） | 未执行 | 否（未进入收口） |

- 归档先于收口提交执行；归档产物随收口提交（**仅本次产物路径**）入库。`openspec archive` 报错 → 记「异常」，停下。
- 本轮关联分支未合并 master，按归档触发门控 [禁止] 归档；`feature/hidden-harbor-rescue` 携带的孤儿 change 不属归档对象。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `docs(admit): 集成收口报告（前置未满足暂停）20261111-133150` | 未推送（未进入收口发布阶段） | T1 骨架提交：仅本报告与 gate 证据；master 本轮前领先 `origin/master` 21 提交，未发布 |
| M | — | — | 无结构提交（无合并、无归档） |

- 收口判定：提交仅限**本次运行产物**（归档产物 + 报告骨架）；HEAD 领先 `origin/master` → 发布；两者解耦，in-progress change 不门控。本轮因前置暂停未执行发布。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 未执行(前置未满足) | 声明面分裂未收敛，入口机器寻址（`deploy/deploy.sh` 读取 `.opencode/machines/active`）与声明面单选冲突，未部署 |
| unit | 未执行(前置未满足) | 同上；本机执行环境声明 `POSIX_SHELL` 位于 `.opencode/exec-env.local.env`，随声明面迁移一并处置 |
| integration（系统内） | 未执行(前置未满足) | 同上 |
| e2e | 未执行(前置未满足) | 同上 |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，三层全跑（见 `integration-standards.md` §九）；失败**不阻断收口**，仅出报告驱动新迭代。本轮未进入该阶段，四行记前置原因。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/hidden-harbor-rescue | 无（missing） | define-audience-faces-converge-templates | 无计划（未表态） | 无迭代声明 / 迭代解析失败（missing）；三件套缺失；孤儿 change（携带但未被任何迭代清单声明）；测试计划缺失（沉默从严）；unit / systest / e2e 证据缺失；静态检查指纹过期 |

- `feature/record-known-issues` 不在本区：机械门禁已过，未合并原因属**前置暂停**（声明面分裂），记入「异常」，不属质量类 `reasons`。
- `feature/hidden-harbor-rescue` 的实质是历史游离副本固化：其唯一改动为把已归档 change `define-audience-faces-converge-templates` 的 4 个文件重新放进 `openspec/changes/`（master 已于 `2026-11-09` 归档同内容）。即使补三件套也不应合并（会把已归档旧正文写回现行工作台）；建议先由 `and-env-tidy` 固化/盘点，再经 `and-feature-discard` 逐对象授权回收，不按准入对象处理。

## 内容面审计

> 按迭代页脚 `**内容面**`（缺省 `code`）调用对应审计 skill 的结论；`code` 面无需填本表。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.11-record-known-issues | code | 不适用（`code` 面无需填本表） | — | — |

## 异常

| 停止点 | 原因 |
|--------|------|
| 准入前置 | 声明面分裂：`.opencode/andops.yaml` 与 `.dsh/andops.yaml` 并存（后者为 2026-11-11 11:00 生成、未入库；`.dsh/machines/` 为空）。按你的选择以 `.dsh` 为唯一声明面。迁移不是文件搬运——`deploy/deploy.sh:223-225` 直接读 `.opencode/machines/active`，`skills/_shared/worktree_merge_check.py:1185` 读 `.opencode/machines/active`，`skills/_shared/tests/check_declaration_keys.py:8` 读 `.opencode/andops.yaml`，另有多处测试夹具假设 `.opencode`；须以新一轮 change 收敛为「入口 / 引擎 / 检查器按声明面根解析」，或改回 `.opencode` 单面 |
| 门禁 | 无（机械判定已实际运行，结果见上） |
| 归档 | 未执行（前置暂停）；另本机未找到 `openspec` 可执行命令，归档通道待下一轮确认 |
| 收口提交与发布 | 未进入收口发布；本轮仅本地提交报告与 gate 证据，master 未推送 |
| 工作区 | master 工作区存在本轮之前的镜像漂移与清单改动（`.dsh/skills` 若干测试夹具、`.opencode/.andops-manifest.json`，后者归 andops-cli）。未纳入本轮提交；交 `and-env-ready` / 下一轮收口处置 |

## 图例

- 短把手：M = `D:/code/andops`（master worktree，本轮执行入口）。
