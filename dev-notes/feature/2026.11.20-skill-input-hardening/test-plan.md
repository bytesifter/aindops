# 迭代测试计划：2026.11.20-skill-input-hardening

- 分支：feature/skill-input-hardening
- 批次：2026.11.20

## 覆盖取舍

- 需求覆盖映射：R-1（盘点过滤与分片）、R-2（入参表与 I6 断言）、R-5（入口锚点表）由 unit 覆盖（引擎 / 契约守卫 / 语义用例）；R-3（`check --json` 位序）与 R-4（同名 Job 拒复用）由 unit（源码形态断言）+ systest（入口契约套件实跑）+ static（shell-syntax）三层覆盖；R-6（声明面单一权威与写点）由 unit（唯一性守卫与处置三要素用例）+ static（shell 语法）覆盖。
- **unit**：六个 change 的引擎与契约判定全部落在 pytest（`skills/_shared/tests/`），是唯一能以毫秒级复跑覆盖闭集校验、投影语义、守卫断言的面；两个被测单位 `andops` / `cli` 均按声明面 `test_units` 计义务。
- **systest**：本轮改动含 `deploy/deploy.sh`（`verb_check` 参数扫描、`job_submit` 同名探测、声明面原语调用）与 `deploy/tests/entry-contract.test.sh`（新增 (16)(17) 组），shell 套件正是 systest 层的内容，必须跑。
- **e2e**：`andops` 零工作负载（生产镜像清单为空，`build` 不产出镜像），端到端演练的唯一对象是部署域全动词链（`build → up → check → smoke → recycle`），其契约组（`(1)(2)(3)(5r)(6)`）已由 systest 的入口契约套件覆盖；e2e 需要集群 + registry 的全链演练对本轮改动无新增判定面。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "六个 change 的引擎/契约判定全部落在 pytest；义务单位 andops + cli 各一份"
  - layer: systest
    stance: needed
    reason: "本轮改 deploy/deploy.sh 三个动词面并新增 (16)(17) 契约组，shell 套件是 systest 层内容"
  - layer: e2e
    stance: not_needed
    reason: "本仓零工作负载（deploy/ 空镜像清单，build 不产出镜像，无应用运行时对象）；端到端唯一对象是部署域全动词链，其契约组已由 systest 的 entry-contract 套件（含 (1)(2)(3)(5r)(6) 组）离线覆盖，e2e 对零工作负载无新增判定面"
```

## 通过标准

- **unit**：入口 `test --layer unit --app andops` 与 `--app cli` 两份证据 `summary.json` 的 `rc` 为 0 且 junit 零 failure；本地等价基线为 `python -m pytest skills/_shared/tests/` 全绿（本轮实测 580 passed）。
- **systest**：入口 `test --layer systest --app andops` 证据 `suites.rc` 为 0；本地等价基线为 `bash deploy/tests/entry-contract.test.sh` 输出 `pass=213 fail=0 skip=7`。
- **static（shell-syntax）**：入口 static 批次执行 `bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh` 且 rc=0，证据落 `latest/checks/shell-syntax.json`。
- **e2e**：本轮 `not_needed`（见表态段理由），不产生证据义务，不记 `not_executed`。
- **共性**：所有证据绑定本轮代码指纹（`norms/AGENTS-test.md` §3.2），改一字即失效重跑。
