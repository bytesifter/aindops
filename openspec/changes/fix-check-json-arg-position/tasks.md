# Tasks

## 1. 编写参数位序契约测试（红）

- [x] 1\.1 编写 (16) 组参数位序契约测试（`deploy/tests/entry-contract.test.sh`，离线：复用 (5) 组 `PATH="${STUB}:${PATH}"` 桩基建，桩面扩展 `verb_check` 调用面——裸 `kubectl get ns` + registry tags `curl` + runner 镜像引用来源）：**(16-a)** 标准文档形态 `check --env test --json` 产出单对象 JSON 读面（`overall` ∈ pass/fail；fail 档 `reason` 非空）；**(16-b)** 首位形态 `check --json --env test` 等价（回归守卫）。验证：新测试先红——(16-a) 现行零输出复现缺陷本体（`deploy/deploy.sh:522` 只认首参）
- [x] 1\.2 编写 **(16-c) 源码形态守卫测试**：grep `verb_check` 全参数扫描循环形态（`--json` 兜底置位 + `--env` 跳过），回潮即红（先例 (14-h)/(15-b)）。验证：先红（修复前 grep 0 命中），留痕实测输出

## 2. 实现 `--json` 全参数扫描（绿）

- [x] 2\.1 实现 `deploy/deploy.sh` `verb_check` 全参数扫描：顶部增 `while/case` 循环（镜像 `verb_recycle` 兜底形态 `deploy/deploy.sh:1594-1602`——`--json) AM_JSON=1; shift` 兜底置位附同款注释、`--env) shift 2` 跳过取值、未知参数 `die` fail-fast），就地判定行不动。验证：1.1 / 1.2 测试转绿；`bash -n deploy/deploy.sh` 通过；`bash deploy/tests/entry-contract.test.sh` 全绿（(3)/(5)/(14)/(15) 组既有断言不受牵动）
- [x] 2\.2 文档同步：`deploy/README.md` 入口动词契约 `check` 行注明标准形态 `check --env <env> --json` 与 `--json` 位序无关（上游同步义务判据 `norms/AGENTS-project.md` §6.3）。验证：文档行与 2.1 行为面一致（标准形态取读面已由 (16-a) 证明）

## 3. 全量守卫（集成检查）

- [x] 3\.1 四项守卫：pytest 全量 + `check_norms` + `check_skill_contracts` + `bash deploy/tests/entry-contract.test.sh`。验证：退出码全 0，输出留痕迭代 `test-reports/guards/`
