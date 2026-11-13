# Tasks

## 1. 契约断言先行（红）

- [x] 1.1 `deploy/tests/entry-contract.test.sh` (14) 组增 **(14-g) 链路级断言**：复现 verb_test 的 local 声明形态（`local EV_ROOT EV_LATEST` 后调 `evidence_root master`），断言环境值仍生效（不现造 governance/<时刻>）。验证：新断言先红（裸 local 清空复现）
  > **实施修正**：(14-g) 落地为**显式继承形态**的链路行为断言 + 追加 **(14-h) 源码形态守卫**（grep 显式继承形态，裸 local 回潮即红）——纯「裸 local 复现」断言在修复后必假绿（形态即缺陷），双层覆盖封堵直测≠链路的 TDD 盲区。(14-h) 先红（修复前 grep 0 命中）实测留痕。

## 2. 实现同步（绿）

- [x] 2.1 `deploy/deploy.sh` verb_test `local EV_ROOT EV_LATEST` 改 `local EV_ROOT="${EV_ROOT:-}" EV_LATEST="${EV_LATEST:-}"`。验证：1.1 断言转绿；`bash deploy/tests/entry-contract.test.sh` 全绿（(14-e)/(14-f) fallback 守卫不动）
  > **实测**：契约套件 `pass=177 fail=0 skip=7`（(14-g)/(14-h) 转绿）；`bash -n` 通过；pytest 391 passed。

## 3. 全量守卫（集成检查）

- [x] 3.1 四项守卫：pytest 全量 + check_norms + check_skill_contracts + 契约套件。验证：退出码全 0，输出留痕迭代 `test-reports/guards/`
  > **实测（2026-11-13）**：norms=0 / contracts=0 / pytest=0（391 passed）/ entry-contract=0（pass=177 fail=0 skip=7），四份 .log 留痕 `dev-notes/feature/2026.11.13-fix-ev-root-clobber-in-verb-test/test-reports/guards/`。
