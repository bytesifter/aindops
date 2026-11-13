# 测试计划

## 覆盖取舍

- 覆盖 R-1、R-2、R-3；不覆盖 `closeout-chain-gaps` 其余 21 项（已在 master 随 `add-dsh-target` 迭代验证并归档）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 本轮验证对象是 unit 层经载体（先 local 后 shared-runner）的派发与证据形态；andops 与 cli 两单位均激活
  - layer: systest
    stance: needed
    reason: 复跑同一树上的 systest 以确认载体切换不影响系统内套件与指纹一致
  - layer: e2e
    stance: not_needed
    reason: 本迭代无入口动词新增；e2e 全动词演练已在上一迭代通过，且零工作负载项目无镜像面变化
```

| 层 | 是否 needed | 理由 | 覆盖 |
|---|---|---|---|
| unit | 是 | 本次验证对象就是 unit 层经 `carrier: local` 的执行与证据形态 | R-1 R-2 |
| systest | 否 | 本迭代无系统内新行为；`local` 载体只影响 unit/static 派发 | — |
| e2e | 否 | 无入口动词新增；e2e 演练已在上一迭代通过 | — |

## 通过标准

- unit（`carrier: local`，`--app andops`）：`summary.json.status=pass`，四件证据齐备；`code_fingerprint` == 引擎现算 `code_fingerprint(HEAD)`。
- R-3：`test --async --layer unit`（在 local 单位上）非零退出且原因含「不支持异步提交」。
- 静态检查：`test --layer static` 仍走原载体（本轮不改），不新增义务。

## 填写规则

本文件收分层表态与通过标准，逐项标注覆盖 R 标识；不写用例正文。
