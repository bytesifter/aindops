# Tasks

> 文档影响：`deploy/README.md`（动词表）、`norms/AGENTS-deploy.md` §三、`skills/and-feature-qualify/references/verify-standards.md` §六、`docs/roadmap.md` §7.1。技术方案层缺位已在 design「上游引用」显式标注（`docs/technical/` 无部署域 topic），不生成技术文档任务。

## 1. 判定唯一化与聚合污染修正（同步基线）

- [ ] 1.1 编写测试：扩展 `deploy/tests/entry-contract.test.sh` 的 kubectl 桩，使 `get job` 可按 job 名返回终态、并可预置异质域文件（`rc.txt` / `junit.xml`）；新增「两单位先败后过」用例，断言第二个单位 `summary.json` 的 `status=pass`。验证：改前运行该用例应红（红因 = 聚合 `rc` 污染），红名单留痕。
- [ ] 1.2 实现：把同步「诚实判定五关」抽为 `derive_verdict(outdir, job_terminal)`；`verb_test` 的单单位判定只读本 Job 事实（`job_terminal` + `rc.txt` / junit / `suites.rc`），聚合只在循环末由 `any_fail` 承担。验证：1.1 转绿，既有同步证据场景不回归，`bash -n deploy/deploy.sh` 通过。
- [ ] 1.3 文档：`deploy/README.md` 判定段补一句「判定唯一实现 = `derive_verdict`；单单位只看本 Job 事实」。验证：README 与实现一致，全仓无第二处五关实现（`grep -n "runner rc 缺失" deploy/` 仅命中一处）。
- [ ] 1.4 文档：`norms/AGENTS-deploy.md` §三 `test` 条目补「同步判定的失败聚合只影响动词退出码，不污染单份证据状态」。验证：`python skills/_shared/tests/check_norms.py .` errors 0。

## 2. collect 收证即派生

- [ ] 2.1 编写测试：升级 `(11-a)` 为双文件断言（`summary.json` 六字段 + `report.md` + `runs/` 归档 + `latest/` 无裸文件 + 认领行移除 + 域已清）；新增 `(11-e)` 失败收证（`rc.txt=1` → `status=fail`；`rc=2` → `not_executed` + reason）与 `(11-f)` 指纹拒绝（句柄 `fp8` 与当前树不符 → 非零退出、报错含「指纹」）。验证：改前该组应红（红因 = collect 未派生 / 未校验）。
- [ ] 2.2 实现：`test --collect` 改为「句柄校验 → 终态确认 → `fp8` 指纹校验 → `derive_verdict` → `evidence_emit`（`latest/` 双文件 + `runs/<ts>-<fp7>/<层>/<单位>/` 归档 junit / rc.txt / suites.*）→ 移除认领行 → 清域」；`carrier` 从 `test_units_for <layer>` 查声明，退化单位省略；移除对 `latest/` 的 `cp -R`。验证：2.1 全绿，`bash -n deploy/deploy.sh` 通过。
- [ ] 2.3 文档：`norms/AGENTS-deploy.md` §三 `test --collect` 条目改为「收证即派生双文件 + 归档 + 指纹校验」，证据形状只指针 `AGENTS-test.md` §3.2。验证：`python skills/_shared/tests/check_norms.py .` errors 0，条目内无 §3.2 正文字段复述。
- [ ] 2.4 文档：`deploy/README.md` 的 `test --collect` 行同步（派生、归档、指纹拒绝）。验证：与 2.2 实现逐项对齐（人工核对，命令与错误文案一致）。

## 3. wait 事实面（runner_rc 与退出码）

- [ ] 3.1 编写测试：新增 `(10-f)`——桩 Job `Complete` 且域内 `rc.txt` 为 `runner rc=1` → `wait` 退出 1、JSON `runner_rc=1` 且 `reason` 含失败来源；域内无 `rc.txt` 时 `Complete` 仍退出 0、`runner_rc=null`。验证：改前 `(10-f)` 应红（红因 = wait 只读 conditions）。
- [ ] 3.2 实现：`wait` 终态读一次性域 `rc.txt`，JSON 增 `runner_rc`；退出码 `0` 仅当 `Complete` 且（`runner_rc` 缺失或 0），`Complete + runner_rc≠0` 退出 1；`phase` 与 timeout / burst 词汇不变。验证：3.1 转绿，(10-a)~(10-e) 不回归，`bash -n deploy/deploy.sh` 通过。
- [ ] 3.3 文档：`norms/AGENTS-deploy.md` §三 `wait` 条目补 `runner_rc` 与退出码含义，并写死「判定唯一输入 = collect 后 `summary.json`，wait 的 rc 只是生命周期词汇」。验证：`python skills/_shared/tests/check_norms.py .` errors 0；与 §3.3 判定权威无强度冲突。
- [ ] 3.4 文档：`deploy/README.md` 的 `wait` 行同步（`runner_rc`、退出码、`--json` 形状）。验证：与 3.2 实现逐项对齐（JSON 键与退出码表）。

## 4. e2e env 解析与健壮传参

- [ ] 4.1 编写测试：新增 e2e env 组——无 `--env` 且 `deploy/envs/` 唯一 `*.env` → 六步全跑、无「未知参数」；多 env 无 `--env` → 非零退出且提示「缺 --env」并列出可选；`--env` 指向不存在的 env 文件 → 快速失败。验证：改前「无 `--env`」场景应红（红因 = 空值吞参数）。
- [ ] 4.2 实现：`verb_test` e2e 分支先解析 env（`--env` > 唯一 `*.env` > `die`）并校验 `deploy/envs/<env>.env` 存在；六步改为数组 / 函数传参（`run_step up --env "$envname" --branch "$BRANCH"` 等），保留 `--env` 不删。验证：4.1 全绿，既有带 `--env` 场景不回归。
- [ ] 4.3 文档：`skills/and-feature-qualify/references/verify-standards.md` §六 e2e 行补 `--env <活跃环境>`，与同节 `check` 行对齐。验证：`python skills/_shared/tests/check_skill_contracts.py` 0 命中。
- [ ] 4.4 文档：`deploy/README.md` e2e 段补「env 缺省解析顺序与多环境快速失败」。验证：与 4.2 实现逐项对齐。

## 5. skill 接线与路线图记账

- [ ] 5.1 文档：`skills/and-feature-qualify` 的异步义务改为固定顺序「`--async` → `wait`（可多轮 burst）→ `collect` → 读 `summary.json`」，写明 Job 失败也要 collect；`references/verify-standards.md` 同步。验证：`check_skill_contracts.py` 0 命中，文本中 `collect` 与 `summary.json` 判定口径一致。
- [ ] 5.2 文档：`skills/and-feature-admit/SKILL.md` 的异步义务同步上述顺序；`references/integration-standards.md` 若含 wait 结论口径则一并改为证据口径。验证：`check_skill_contracts.py` 0 命中。
- [ ] 5.3 文档：`docs/roadmap.md` §7.1 三行（F-01 / F-20 / F-03）状态改为 `已派发(close-async-evidence)`，去向列改为 `close-async-evidence`。验证：状态取值仍在闭集内；三行编号连续、无重复；表仍不参与门禁（语句未变）。
- [ ] 5.4 验证：`python skills/_shared/local_copy_sync.py` 同步运行期副本，确认 `skills/` 文本与装配面副本一致。验证：脚本输出「0 处不一致」。

## 6. 集成验证

- [ ] 6.1 离线全量：`bash deploy/tests/entry-contract.test.sh` 全套绿；`bash -n deploy/deploy.sh` 通过；`check_norms.py .` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 均退出 0。验证：命令逐条退出码 0，失败项零。
- [ ] 6.2 真机双轮（目标机）：异步 unit 绿/红各一次——绿轮 `wait` 退出 0、collect 出 `status=pass`；红轮 `wait` 退出 1 且 `runner_rc=1`、collect 出 `status=fail`，并与 `rc.txt` 一致。验证：两轮证据与 `wait --json` 结论一致，失败轮不出现假绿。
- [ ] 6.3 门禁寻址：在 master worktree 以 `worktree_merge_check.py --dir <master> --branch feature/close-async-evidence --ref feature/close-async-evidence` 定位本轮证据，`evidence_source` 指向 `latest/<层>/<单位>/summary.json`。验证：按 `code_fingerprint` 命中，判 `pass`（本 change 自身证据）。
- [ ] 6.4 真机 e2e：不传 `--env` 驱动 `test --layer e2e`，六步完成并落 `latest/e2e/` 双文件。验证：无「未知参数」失败，e2e 证据可读。（不要求 systest 全绿——F-19 迁面残留不在本 change。）
