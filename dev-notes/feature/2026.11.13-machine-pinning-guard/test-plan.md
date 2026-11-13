# 迭代测试计划：2026.11.13-machine-pinning-guard

```markdown
# 迭代测试计划：2026.11.13-machine-pinning-guard

- 分支：feature/machine-pinning-guard
- 批次：2026.11.13

## 覆盖取舍

- unit 必跑：本轮改 `worktree_merge_check.py`（解析器 + advisory 字段）与 `assess.py`（机械映射），pytest 是其直接判定面（merge_check 109+ 用例、assess 3 用例）+ node CLI 套件回归。
- systest 保留：改动触及共享引擎 `worktree_merge_check.py`，shell 套件层存在消费它的收口 / 看管测试（worktree 系列套件），全量回归防接口漂移。
- e2e 豁免：e2e 演练守护对象是部署域全动词链路（build→up→check→smoke→recycle），本轮零改动 `deploy/`，链路行为不受本轮影响。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: ""
  - layer: systest
    stance: needed
    reason: ""
  - layer: e2e
    stance: not_needed
    reason: "本轮零改动 deploy/ 部署域，e2e 守护的全动词链路行为不受影响；unit+systest 已覆盖本轮改动的直接判定面与 shell 回归面"
```

## 通过标准

- unit（覆盖 R-1 + R-2 判据摘要的 pytest 面）：pytest 全绿（skills/_shared/tests 全量含新增 machine_pointer / machine_pinning 用例；and-feature-assess/tests 3 用例）且 node CLI 套件退出 0——runner `runner_rc=0`、`summary.json` status=pass。
- systest（R-1 / R-2 的 shell 回归面：共享引擎改动不破坏收口 / 看管套件）：全部 shell 套件 rc=0（`suites.rc` 无失败行），`summary.json` status=pass。
- e2e：显式豁免（无证据义务）；如门禁复判需要，另行补跑。
```
