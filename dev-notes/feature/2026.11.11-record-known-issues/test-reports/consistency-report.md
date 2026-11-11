# 一致性核对报告：record-known-issues / backfill-known-issues / migrate-self-host-face-to-dsh

- **核对日期**：2026-11-11
- **核对对象**：三个 change 的工件声明 ↔ 实现侧（`docs/roadmap.md` §7.1、两个收口 skill 的 `references/`、本仓装配面与 `cli/src`）
- **工作树**：`feature/record-known-issues`；判定时 HEAD = `388da0e`（相对 master `f973215` 领先 21 提交）
- **档位留痕**：`delivery`；判定按证据强度——仅带 `<file>:<lines>` 的 CRITICAL 才阻断闭环
- **结论字段**：**可复核 CRITICAL 数：0**

## Verification Report

### Summary

| 维度 | 结论 |
|---|---|
| Completeness | `record-known-issues` 12/12、`backfill-known-issues` 6/6、`migrate-self-host-face-to-dsh` 22/22 —— 均为 `verdict=complete` |
| Correctness | Spec Coverage **Not applicable**（三 change 均 `skip_specs: true`，`validate --strict` 通过并留 INFO） |
| Coherence | Design Adherence **通过**（逐条对照见下） |

### Design Adherence（逐 change 对照证据）

**record-known-issues**

| 声明 | 实现证据（file:lines） | 判定 |
|---|---|---|
| 落点 = `docs/roadmap.md` §7.1 | `docs/roadmap.md:138`；§十 定位条 `docs/roadmap.md:181` | 一致 |
| 列语义与状态四态闭集 | `openspec/changes/record-known-issues/design.md:64-72` ↔ 表内取值全在闭集（脚本核对 0 违规） | 一致 |
| 「发现即登记」义务落两个 skill | `skills/and-feature-qualify/references/verify-standards.md:176`；`skills/and-feature-admit/references/integration-standards.md:124` | 一致 |
| 版本化 | `docs/roadmap.md:183-184`（`最后更新` 2026-11-11 / `版本` 1.2） | 一致 |

**backfill-known-issues**

| 声明 | 实现证据（file:lines） | 判定 |
|---|---|---|
| 新增 `F-14` / `F-15` / `F-16` | `docs/roadmap.md:159` / `:160` / `:161` | 一致 |
| 两处一致（表 ↔ D2） | `openspec/changes/record-known-issues/design.md:60-62` ↔ 同上三行（编号/状态/去向逐行相同） | 一致 |
| 迭代声明追加 | `dev-notes/feature/2026.11.11-record-known-issues/README.md:20` | 一致 |

**migrate-self-host-face-to-dsh**

| 声明 | 实现证据（file:lines） | 判定 |
|---|---|---|
| 自用面迁 `.dsh`、`.opencode` 不存在 | `declaration_root.py .` → `.dsh`（退出 0）；`.dsh/andops.yaml`、`.dsh/machines/active`（`101`）、`.dsh/.andops-manifest.json` 齐；`Test-Path .opencode` = False | 一致 |
| 入口去硬编码（双宿主内联探测） | `deploy/deploy.sh:222-232`（`HOST_DIR` 探测 + 分裂 `die`）；git bash 语法通过、`MACHINE=101` | 一致 |
| 引擎机器指针走声明面根 | `skills/_shared/worktree_merge_check.py:1178-1196`（`declaration_root.detect()`）；门禁 `reverify.machine_pointer="101"` | 一致 |
| 声明面键校验去硬编码 | `skills/_shared/tests/check_declaration_keys.py:16-19`（`detect()`）；`[4.3] 0 处缺失` | 一致 |
| 守卫去重 | `skills/_shared/tests/check_skill_contracts.py:53-56`（`HOST_DIRS`/`COMMAND_HOSTS` 各 1）；`def host_dirs` 1 处 | 一致 |
| `init` 宿主选择显式化 | `cli/src/args.ts:88`（`target: ""`）；`cli/src/commands.ts`（`resolveInitTarget`，显式 > 已装提示走 update > 报错） | 一致 |
| 换宿主 fail-closed | `cli/src/commands.ts`（异宿主或双面 → 抛出且不改盘）；`cli/test/dsh.test.mjs` 3 例覆盖 | 一致 |
| 版本 0.2.0 | `cli/src/version.ts:2`；`cli/package.json:3`；`.dsh/.andops-manifest.json` `cliVersion=0.2.0`（`and-env-ready` S0 PASS） | 一致 |

### Issues by Priority

- **CRITICAL**：（无）
- **WARNING**：2 条
  - `openspec/changes/record-known-issues/tasks.md:7` 验证语句仍写「按 `design.md` D2 的 **12 行**表」，而 D2 已扩到 18 行（`openspec/changes/record-known-issues/design.md:60-62`）——历史工件描述过时，无行为影响。
  - `docs/roadmap.md:140` 表头写「最后更新 2026-11-11」，但本轮 `migrate-self-host-face-to-dsh` 又新增了 `F-17`/`F-18`（`docs/roadmap.md:162-163`）——同日多次改动未再刷新表头文字（数值仍正确）。
- **SUGGESTION**：1 条
  - `skills/_shared/templates/qualify-report.md` 无「内容面审计」小节，而 `skills/and-feature-qualify/SKILL.md:61` 要求写入；本次报告按 SKILL 补该节并标注（已登记 `F-07`，`docs/roadmap.md:152`）。

### Final Assessment

三份 change 的设计声明与实现逐条对齐，无可复核 CRITICAL；2 条 WARNING 均为文档陈旧、1 条 SUGGESTION 指向已登记模板缺口。

**可复核 CRITICAL 数：0**
