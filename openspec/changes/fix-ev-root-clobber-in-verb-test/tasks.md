# Tasks

## 1. 契约断言先行（红）

- [ ] 1.1 `deploy/tests/entry-contract.test.sh` (14) 组增 **(14-g) 链路级断言**：复现 verb_test 的 local 声明形态（`local EV_ROOT EV_LATEST` 后调 `evidence_root master`），断言环境值仍生效（不现造 governance/<时刻>）。验证：新断言先红（裸 local 清空复现）

## 2. 实现同步（绿）

- [ ] 2.1 `deploy/deploy.sh` verb_test `local EV_ROOT EV_LATEST` 改 `local EV_ROOT="${EV_ROOT:-}" EV_LATEST="${EV_LATEST:-}"`。验证：1.1 断言转绿；`bash deploy/tests/entry-contract.test.sh` 全绿（(14-e)/(14-f) fallback 守卫不动）

## 3. 全量守卫（集成检查）

- [ ] 3.1 四项守卫：pytest 全量 + check_norms + check_skill_contracts + 契约套件。验证：退出码全 0，输出留痕迭代 `test-reports/guards/`
