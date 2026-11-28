# Tasks

## 1. 测试侧自清（先测后实现）

- [x] 1.1 写用例：在 `deploy/tests/entry-contract.test.sh` 增「cleanup 覆盖本轮全部派生 ns」场景——用桩 kubectl 记录本轮建出的 ns，模拟退出走 `cleanup()`，断言**每一个**已建 ns 都收到删除请求。验证：实现前旧 `cleanup()` 只覆盖 `BRANCH` / `ITER_BRANCH`，`GUARD_BRANCH` / `D6D_BRANCH` / `D6M_BRANCH` 派生的 ns 无删除请求（用例红）。
- [x] 1.2 实现：`cleanup()` 改为逐分支变量派生 ns 后调 `recycle --env test --ns <ns> --branch <分支>`；空值跳过、失败不影响退出码。验证：1.1 转绿；既有用例组（5）/（6d）不回归。

## 2. `prune --scope ns` 存量收敛（先测后实现）

- [x] 2.1 写用例：桩 kubectl 造四类 ns（① 命中且过年龄门 ② 命中但未过年龄门 ③ 命中但含 `Running` pod ④ 形态不符），断言 `--scope ns --dry-run` 只把 ① 列入删除计划、②③④ 各有明确跳过原因；断言非目标机（无 kubectl）输出 `not_applicable`。验证：实现前 `--scope ns` 不在档位闭集，`prune: --scope 只接受 images|tmp|all` 即红。
- [x] 2.2 实现：`verb_prune` 档位闭集扩 `ns`；`_prune_ns` 按 D2 判据（候选形态 / 年龄门 / 活跃性守卫 / 四态计数 / `--yes` 才删）实现，复用 `_prune_tmp` 的报告形态。验证：2.1 四类断言全绿；`--scope all` 串行跑 images / tmp / ns 且退出码按「任一删除失败即非零」聚合。

## 3. 规范与默认值

- [x] 3.1 更新 `norms/flow/AGENTS-deploy.md` §3.2：增 `prune --scope ns` 判据段（候选面 / 年龄门 / 活跃性守卫 / dry-run 与 yes 门 / 非目标机 not_applicable / [禁止] 与镜像候选混判）。验证：`python skills/_shared/tests/check_norms.py .` rc=0 且 §3.2 段内可检出 `--scope ns` 与「仍在使用」判据。
- [x] 3.2 更新 `norms/agents-defaults.yaml` 的 `deploy` 段：增 `contract_ns_reclaim_age_days: 7` 与注释（判据指针 §3.2）。验证：`_prune_ns` 读取该键生效（改值后 dry-run 候选集随之变化，由 2.1 用例覆盖）。

## 4. 集成验证

- [x] 4.1 跑 `bash deploy/tests/entry-contract.test.sh` 全绿（离线组），并核对本轮退出后无遗留 ns（桩环境断言）。验证：脚本输出汇总 rc=0 且 cleanup 覆盖面用例 pass。
- [ ] 4.2 目标机跑一次 `prune --env test --scope ns --dry-run`，把候选清单（ns 全名 / 年龄 / 活跃性判定）记入本迭代验证报告，真实删除交人工确认。验证：dry-run 输出可读、候选数与存量核对一致；报告含该节。

## Workflow follow-up

- 存量 30 个 ns 的真实回收：`--dry-run` 结果经人工确认后以 `--yes` 执行一次，结果（已回收 / 已不存在 / 仍在使用 / 删除失败四态计数）入验证报告并回填 F-33 关闭依据。
