# Tasks

## 1. 按名解析迭代目录（先测后实现）

- [x] 1.1 写用例：`AM_LIB_ONLY` 下直测新解析函数四场景——① 目录名存在且形态合法 → 输出该目录；② 目录名形态非法（缺批次前缀 / 多段路径 / 空）→ 非零退出并点名期望形态；③ 目录不存在 → 非零退出；④ 同名目录页脚声明了别的 `**分支**` → 非零退出（与既有 `--branch` 派生的 fail-closed 一致）。验证：实现前函数不存在（用例红）。
- [x] 1.2 实现：`deploy.sh` 增按名解析（形态校验 + 存在性 + 页脚冲突检查），供 `evidence_root` 消费；不得回落后缀匹配。验证：1.1 四场景全绿；既有 `iter_dir` 用例不回归。

## 2. `test` 增 `--iteration` 与优先级（先测后实现）

- [x] 2.1 写用例：组 (14) 扩场景——① 只给 `--iteration` → 证据根 = 该迭代 `test-reports`；② `--iteration` + 双段 `EV_ROOT` / `EV_LATEST` 同时给 → 以 `--iteration` 为准且 stderr 有冲突提示；③ `--iteration` 非法 → 非零退出且不建任何目录；④ 不给 `--iteration` → 现状分支派生不变（回归）。验证：实现前 `--iteration` 未知参数即 die（用例红）。
- [x] 2.2 实现：`verb_test` 解析 `--iteration`（模型同 `--branch`，含 `--collect` 形态继承）；`evidence_root()` 按 D3 优先级改造；`usage()` 补一行。验证：2.1 四场景全绿；`test --layer ... --collect --job ...` 走同一优先级。

## 3. 规范

- [x] 3.1 更新 `norms/flow/AGENTS-deploy.md` §一 `test` 动词面：补 `--iteration <目录名>` 与优先级（显式迭代 > 双段显式环境 > 分支派生）、明确「只钉证据根、不派生 `ns`」。验证：`python skills/_shared/tests/check_norms.py .` rc=0 且该行可检出 `--iteration`。

## 4. 集成验证

- [x] 4.1 跑 `bash deploy/tests/entry-contract.test.sh` 全绿（离线组），组 (14) 与新用例均 pass。验证：脚本汇总 rc=0。
- [ ] 4.2 在本迭代实跑一次「分支名与迭代名不一致」的形态：`bash deploy/deploy.sh test --layer static --env test --branch <无关分支> --iteration <本迭代目录>`，断言证据落到指定迭代且 `ns` 仍由 `--branch` 派生。验证：证据文件出现在目标迭代目录、`ns` 名与 `--branch` 一致；结论入验证报告。

## Workflow follow-up

- F-02 的原临时对齐手段（补页脚 `**分支**` 行 / 改分支名）在本 change 后不再是必要路径；由 master 侧在台账关闭时记「声明制落到执行面」。
