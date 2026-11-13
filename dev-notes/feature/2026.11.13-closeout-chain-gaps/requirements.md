# 需求

## 需求清单

| 标识 | 需求 | 来源 |
|---|---|---|
| R-1 | 入口 `deploy.sh test --layer` 对声明为 `carrier: local` 的被测单位，在本机（入口所在机器）派发执行，不启容器，产出同构 `summary.json` + `report.md` + `rc.txt` + `junit.xml` | `openspec/changes/closeout-chain-gaps/tasks.md` 5.2 |
| R-2 | `local` 载体产出的证据 `code_fingerprint` 与同一棵树的 `shared-runner` 证据一致（同一棵树 → 同一指纹） | 同上（5.2「比对指纹」） |
| R-3 | `carrier: local` 与 `--async` 组合时 fail-closed 拒绝（本地为即时执行，异步无意义） | `deploy/deploy.sh` 实现；`norms/AGENTS-deploy.md` §10.1 |

## 优先级

R-1 > R-2 > R-3。

## 判据摘要

- R-1：101 上 `deploy.sh test --layer unit --app andops` 走 `local` 分支（日志含 `test carrier=local`），证据四件齐备。
- R-2：`summary.json.code_fingerprint` == 101 worktree 的 `code_fingerprint(HEAD)`（引擎现算）。
- R-3：`test --async --layer unit` 在 `local` 单位上返回非零并给出「不支持异步提交」原因。

## 下游承接项

- 若验证通过，5.2 勾掉 → `closeout-chain-gaps` 可走准出/准入归档；
- 声明面 `carrier: local` 是否长期保留（对齐 5.3）由本轮结论决定并记入 design。

## 填写规则

本文件收需求清单、优先级、判据摘要与下游承接项；不写实现细节。
