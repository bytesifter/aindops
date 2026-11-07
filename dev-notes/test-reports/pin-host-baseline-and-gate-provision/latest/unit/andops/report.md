# unit 层测试证据 pin-host-baseline-and-gate-provision / andops

- 时间：2026-11-07T11:12:00+08:00
- 层：unit
- 被测单位：andops
- 分支：master
- 档位（profile）：delivery
- 代码指纹：`ec4212522625`
- 执行载体：shared-runner
- 标准版本：2.4

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 617 |
| 通过 | 617 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |

- 计数单位：断言（每个 `PASS` 行计 1 项；25 个套件合计 617 项）

## 用例数变化

- 相对同一「层 × 被测单位」上一份证据：首轮

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `addressing.test.sh` | 通过 | 41 项断言 |
| `apparmor-unification.test.sh` | 通过 | 20 项断言 |
| `capability-selection.test.sh` | 通过 | 25 项断言 |
| `check-host-baseline.test.sh` | 通过 | 40 项断言 |
| `check-ingress-probe.test.sh` | 通过 | 39 项断言 |
| `cpu-quota-default.test.sh` | 通过 | 7 项断言 |
| `floor.test.sh` | 通过 | 57 项断言 |
| `host-baseline-gate.test.sh` | 通过 | 29 项断言 |
| `host-baseline-manifest.test.sh` | 通过 | 25 项断言 |
| `host-watch.test.sh` | 通过 | 19 项断言 |
| `image-name-align.test.sh` | 通过 | 3 项断言 |
| `ingress-config-declared.test.sh` | 通过 | 14 项断言 |
| `invariants.test.sh` | 通过 | 11 项断言 |
| `machine-env-prefix.test.sh` | 通过 | 56 项断言 |
| `observe-consistency.test.sh` | 通过 | 6 项断言 |
| `observe-readonly.test.sh` | 通过 | 6 项断言 |
| `owner-coverage.test.sh` | 通过 | 20 项断言 |
| `owner-gate.test.sh` | 通过 | 51 项断言 |
| `prepare-configure-contract.test.sh` | 通过 | 6 项断言 |
| `provision-dag.test.sh` | 通过 | 10 项断言 |
| `registry-ui-surface.test.sh` | 通过 | 8 项断言 |
| `runner-images.test.sh` | 通过 | 50 项断言 |
| `storage-class.test.sh` | 通过 | 10 项断言 |
| `version-compare.test.sh` | 通过 | 15 项断言 |
| `version-defaults.test.sh` | 通过 | 49 项断言 |

## 关键风险

- 本轮新增的 8 个套件（`apparmor-unification` / `check-host-baseline` / `check-ingress-probe` / `host-baseline-gate` / `host-baseline-manifest` / `host-watch` / `ingress-config-declared` / `version-compare`）覆盖门禁负向路径（1 → `exit 4`、零写流量）、ingress L2 的堆叠态与未测得 fail-closed、监测停摆与漂移分裂；其余 17 个套件为既有回归。
- 门禁与判定逻辑以桩覆盖，真机行为由 e2e 层（115）承担；两层不互相替代。
- 本轮在真机上暴露的三个存量缺陷（containerd 子表缩进锚定、停运行时后 `die` 留下停机态、buildkit 执行器根 cgroup 只等不建）已补功能桩断言，见 `apparmor-unification.test.sh` 与 `cpu-quota-default.test.sh`。

## 附加检查

| 检查 | 结果 |
|------|------|
| `bash -n` 全部 shell 脚本与测试套件 | rc=0（见 `../raw/static-shell-syntax.txt`） |
| 逐套件 rc | 25/25 rc=0（见 `../raw/unit-andops-rc.tsv`） |
