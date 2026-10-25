# and-feature-qualify 验证报告（feature/remove-specs）

- 时间：2026-10-25 14:52 启动 → 22:04 全链 pass
- 分支：feature/remove-specs（HEAD = db29f27，证据指纹 29e0916 = db29f27 全链一致）
- 档位：delivery；环境：`env: "auto"`（目标机 101，ensure-ready `{"overall":"pass"}`）
- 测试计划：`dev-notes/test-plans/remove-specs/README.md` v1.1（三层全跑，2N+1=5 份证据）

## 分层测试证据（全部经入口动词，指纹一致）

| 层 × 应用 | status | cases/passed/failed | 证据落点（§3.2 契约） |
|-----------|--------|--------------------|----------------------|
| unit × andops | pass | 148 / 148 / 0（pytest 双目标：shared 122 + article 26） | `latest/unit/andops/` |
| unit × cli | pass | 100 / 98 / 0（+2 skipped，node --test junit） | `latest/unit/cli/` |
| systest × andops | pass | 16 / 16 / 0（shell 套件，suites.rc 全 rc=0） | `latest/systest/andops/` |
| e2e × 项目 | pass | 演练型（无 junit 计数） | `latest/e2e/`（无 app 段） |

e2e 明细：部署域全动词演练六步（build → up → check → smoke → recycle ×2）全过 + **宿主侧入口契约测试首次入链即全过**（build 幂等 / up 零工作负载 / check JSON 契约 / recycle 重入 / e2e 布局断言 `latest/e2e/summary.json`，`AM_CONTRACT_GUARD=1` 防递归生效）。

## 前置门禁与留痕（§二）

- 入口门禁：`worktree_ops_gate.py` **allowed**（非 master 当前会话 worktree）
- 完成性三态：remove-specs 27/27 complete；converge-openspec-workbench-norms 9/9 complete；fix-entry-test-contract 9/10 incomplete（唯一未勾 4.2）→ **人判留痕**：4.2 语义即「经本轮 qualify 目标机链路执行全链验证」，执行载体为本闭环自身，经人确认按「G3 试跑过后勾 4.2 再随证据提交」放行（非 apply 未完成）；已于全链 pass 后勾选并随本证据提交
- 本地镜像同步：diff 命中 `skills/`（14 文件）→ 运行 `local_copy_sync.py` → `{"mirrored": 0, "removed": 0}`（运行期副本已一致）
- 同步主干：merge master = Already up to date（master 5c757bf = merge-base）
- 一致性核对：`consistency-report.md` v2.0——**可复核 CRITICAL 数：0**（1 项未完成任务 finding 经人判消解即上述 4.2）

## 运行时修复叙事（本轮 qualify 驱动，三轮迭代）

1. **r1（6b01c9c 前身 b9d5a5b 首跑）**：unit/cli fail——CLI 套件首次入链暴露存量缺陷（preflightRegistry 被 readRegistry 倒挂，`cli/src/commands.ts` 三处对调），**人判扩面**修复；unit/andops pass 148 ✓
2. **r2（ebc188d）**：unit/cli 仍 fail——「junit 用例数为 0」：node junit reporter 无 testsuite 层（design 决策 2 风险预言命中），求和改双口径；unit 双 pass 但 e2e fail——「演练步失败：build」
3. **r3（db29f27）**：e2e fail 根因（bash -x 铁证）：加载段 `cd REPO_ROOT` 后 e2e 演练子调用按相对路径找脚本 rc=127——ENTRY_PATH 绝对化；随后**全链重跑四份证据全 pass**（指纹 29e0916）

失败轮 runs（c63bf63 / 334d4073 两代）已回捞留档于 `runs/`（审计叙事），latest 为 db29f27 终态。

## 产物提交与推送

- 证据随分支提交（本文件 + latest/ + runs/ + 测试计划 v1.1 + 一致性核对报告 + 产物回写）
- G3 试跑：`worktree_merge_check.py` 三 change 逐个——**converge-openspec-workbench-norms tier 1 allowed**（纯规范文档类，无证据要求）；**remove-specs（feature 目录名口径）第二轮全链后复跑 allowed=true**（tier 2，per_layer unit/systest/e2e 全 pass）；fix-entry-test-contract 与 remove-specs 共用 feature 目录，admit 时随 `--change remove-specs` 判定

### 证据重出叙事（stale 消解，2026-10-25 22:10）

4.2 勾选随产物提交（db2de29）使代码指纹漂移 → G3 首跑 stale（四层「证据已过期」）→ 以 db2de29 为 HEAD 重出全链四份证据（新指纹 52cd2bc = db2de29 终态）→ 重出提交 c43f06d 仅含 `dev-notes/test-reports/`（剔除面，指纹不变）→ **G3 复跑 allowed=true**：unit/andops 148/148、unit/cli 100（98+2 skip）、systest 16/16、e2e pass（演练六步 + 宿主侧契约测试），与首跑结论逐项一致。

**最后更新**：2026-10-25 ｜ **版本**：1.1
