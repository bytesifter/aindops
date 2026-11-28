# Tasks

## 1. 登记表扩列（权威侧，先于本表）

- [x] 1.1 `skills/_shared/references/inventory-contract.md` §能力登记表：表头增 4 列 `worktree_write` / `scheduled_trigger` / `subagent_orchestration` / `child_session_archive`；原有 4 列不动。验证：表头列数 = 1（宿主）+ 8（槽位）共 9 列；两行格数同为 9（实测 9 / 9 / 9）。
- [x] 1.2 `dsh` 行据实填格：`worktree_write` = 读 + 建删（`create_worktree` + git 原生移除）；`scheduled_trigger` = `tool`；`subagent_orchestration` = `tool`；`child_session_archive` = `无（N/A（dsh 不支持 子会话归档））`。验证：四格值齐全；`child_session_archive` 含 `N/A` 与「不支持 子会话归档」原文。另：同轮修正本行「tidy 亦可消费删除通道」→「实删 owner 单值为 `and-feature-discard`」（随 `restore-session-delete-ownership` 归属回退，属同批口径一致）。
- [x] 1.3 `opencode` 行据现状填格：`worktree_write` = 读 + 建删（治理）；其余三列 = `未验证`。验证：三格为 `未验证`，无「可用」类断言。
- [x] 1.4 表下说明补两条：① `未验证` = 无实证、不等于不可用，消费方须先实测再填；② 登记表当前**无机械守卫**，改列须人工复核（履历同记）。验证：两段说明在位且履历含无守卫声明。
- [x] 1.5 `child_session_archive` 格值附 F-138 实证指针（`dev-notes/issues.md` F-138）。验证：该格或说明行含 `F-138` 指针。

## 2. 边界表收编（指针侧）

- [x] 2.1 `skills/_shared/references/host-boundary.md` §五：`local-worktree / feature-branch.供给` 行去掉「未入登记表」，改为指向 `worktree_write` 列。验证：该行含 `worktree_write`，不含「未入登记表」（残留 1 处「未入登记表」只在 2026-11-23 变更记录，属历史留痕）。
- [x] 2.2 同节 `scheduled-trigger / subagent-orchestration` 行改为「见登记表 `scheduled_trigger` / `subagent_orchestration` 列」，并把子会话通道单列为一行指向 `child_session_archive`（值为 N/A）。验证：该行不含「无对应槽位列」；子会话行含 `child_session_archive`。
- [x] 2.3 同节**不复制格值**：两行只写列名与能力有无结论，不写 `tool` / `N/A` 原文格值。验证：§五 表体中 `tool` 与 `N/A（dsh` 0 命中（顺带修掉本节旧行 `session_archive` 的复制格值）。
- [x] 2.4 变更记录各记一条：`host-boundary.md` 记「槽位收编（4 列）」；`inventory-contract.md` 记「能力登记表扩列」。验证：两文件变更记录各含一条 2026-11-27 条目。

## 3. 守卫与同步复核

- [x] 3.1 `python skills/_shared/tests/check_host_boundary_rows.py` rc=0（行集未变）。验证：rc=0 且输出无行集缺口（实测 `OK（A=26 对象 / 边界表对象行=27（预留 1）/ 设施行=2）`）。
- [x] 3.2 `python skills/_shared/local_copy_sync.py`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0；`python skills/_shared/tests/check_norms.py .` rc=0。验证：三条命令 rc=0（sync 镜像 2 件、副本 0 处不一致、norms rc=0）。
- [x] 3.3 人工核对登记表：列数 / 格数与两行对齐；`未验证` 与 `N/A` 分布符合 design D2。验证：核对结论写入准出报告（本 change 无自动守卫，人工项须留痕）——实测表头 9 列 / `opencode` 行 9 格（3 处 `未验证`）/ `dsh` 行 9 格（`child_session_archive` 为 `N/A`），符合 D2。

## 4. 文档影响

- [x] 4.1 文档影响分析：本 change 只改 `skills/_shared/references/` 两张表，不改 `docs/`；实测命中 1 处——`docs/architecture/compatibility.md:82`，其为指向 `host-boundary.md` 的**指针**（只列触达区行名，不列槽位清单），无需改动；`docs/architecture/system-model.md` 无槽位清单引用。验证：命中项逐条确认无需改，结论记入本行。

## Workflow follow-up

- 本 change 只落**登记面**；消费侧三件仍各自在途：`F-138`（子会话通道处置口径）、`F-151`（A 表 `child-session` 类与预留白名单摘除）、`D-19`（回收触发面选型）。
- `F-151` 合并后 [必须] 摘除 `host-boundary.md` §六 的预留白名单 `child-session`（本 change 不动该白名单）。
- 能力登记表的机械守卫属另一主题，登记为后续候选（本 change 不新增脚本）。
