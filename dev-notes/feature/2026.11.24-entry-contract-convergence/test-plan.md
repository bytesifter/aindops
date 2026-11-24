# 迭代测试计划：entry-contract-convergence

- 分支：feature/entry-contract-convergence
- 批次：2026.11.24

## 覆盖取舍

- **取舍口径**：验证成本 × 风险。本迭代改的是入口执行树（R-1～R-4）、契约测试沙箱与断言（R-5～R-7）、帮助面与报错文案（R-8～R-9）、架构文档口径（R-10）；前七条触及运行时行为或证据可信度，**风险高、成本中**——必须走目标机三层；后三条为文档 / 文案面，**风险低、成本低**——静态检查 + 单层即可覆盖。
- **已确认（2026-11-24，三层均 `needed`）**：unit 因入口脚本改动必须有离线单测兜底；systest 因改动落在 `deploy/` 域且项目声明的 systest 义务单位覆盖该域；e2e 因 R-9 / R-10 的行为与文档一致性只能在目标机全动词链下观察，且 R-6 的破树红态落该层。表态段已按确认结果写入。
- **一次性补偿面**：R-6 的「守卫先判红」要求**在未修树上**跑一次（`pass=230 fail=14`）——这是 TDD 红态证据，属 e2e 层的额外一轮，计入证据。
- **N/A 说明**：R-10 为纯文档口径，其「验证」= `check_docs.py` + 集合对拍，不需要目标机；若人裁决 systest `not_needed`，则 R-8～R-10 的静态面由 e2e 层承载。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "入口脚本 deploy/deploy.sh 改动必须有离线单测兜底；契约套件（entry-contract.test.sh）本身即 unit 层载体，R-1～R-7 的可判定面全落在此。"
  - layer: systest
    stance: needed
    reason: "本轮改动落在 deploy/ 域，项目声明的 systest 义务单位覆盖该域；shell-syntax 等静态检查经该层证据面寻址。"
  - layer: e2e
    stance: needed
    reason: "R-9 / R-10 的行为与文档一致性只能在目标机全动词链下观察；R-6 的破树红态（pass=230 fail=14）与修后绿态均需在 e2e 层取证。"
```

> 本段为唯一机器读表态点。已由人于 **2026-11-24** 确认三层均 `needed`（确认记录见 `dev-notes/analysis/20261124-iteration-draft/report.md` §四）。

## 通过标准

- **unit（R-1～R-7）**：目标机 `test --layer unit` 全绿，`latest/unit/*/summary.json` 的 `status = pass` 且 `rc.txt` = 0；契约套件 `bash deploy/tests/entry-contract.test.sh` 的 `fail` 计数 = 0。
- **systest（R-1～R-7 的域面）**：`test --layer systest` 全绿，`summary.json` `status = pass`；`shell-syntax`（`bash -n deploy/deploy.sh deploy/tests/*.test.sh`）旧态与新态均 rc=0。
- **e2e（R-1～R-10）**：`test --layer e2e` 产出 `status = pass` 的 `summary.json`（`reason` 为空）；入口契约步 `fail=0`；R-6 的破树红态（`pass=230 fail=14`）与修后绿态（`fail=0`）两轮证据齐备。
- **静态面（R-8～R-10）**：`python skills/_shared/tests/check_docs.py .` rc=0；`python skills/_shared/tests/check_norms.py .` rc=0（规范修订后）；一次性对拍脚本输出「指针命中 / 必备 7 / 可选 2 / 暴露 8」且对称差为空。
- **纪律**：所有运行时验收读面 [必须] 来自目标机（本机无 `bash`）；`fail` 计数以套件**实测汇总**为准，[禁止] 以写死条数作验收依据（F-131 / F-162 会互改同组断言）。
