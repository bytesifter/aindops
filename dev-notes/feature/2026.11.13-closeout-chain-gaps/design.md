# 技术决策摘要

## 背景与约束

- `closeout-chain-gaps` 的 21/22 项已落地 master（`deploy.sh` 已有 `local_run` / `local_static_run`），唯一未完成是 5.2 的**验证**。
- 入口 `deploy.sh` 在**入口所在机器**执行；`local` 载体 = 该机器本机直跑（不启容器），`shared-runner` = ns 内 Job。
- 证据按 `code_fingerprint` 寻址，同一棵树必须同指纹。

## 决策摘要

| 编号 | 决策 | 覆盖 |
|---|---|---|
| D1 | 选 `andops` 单位（pytest，环境无关）切到 `carrier: local`，`cli` 保持 `shared-runner` 作对照 | R-1 |
| D2 | 验证在 101（`~/.andops/repos/andops.git` 的 `closeout-chain-gaps` worktree）执行，git 由 skill 直驱、runtime 归入口 | R-1 R-2 |
| D3 | 指纹比对取「证据 `code_fingerprint`」vs「引擎 `code_fingerprint(HEAD)` 现算」，两者相等即通过 | R-2 |
| D4 | 验证后**保留** `carrier: local` 声明并同步 `deploy/project.yaml` 注释（对齐 5.3「按实际载体改或补说明」） | R-1 R-3 |

## 关键取舍

- 不加"临时开关"绕过声明面：声明面就是被测面，改声明再验证才是 5.2 的本意。
- 不同时把 `cli` 切 `local`：`npm ci` 依赖重，且 `cli` 已有 `shared-runner` 证据，保留对照更有诊断价值。

## 验证结论（2026-11-13，101）

| 判据 | 结果 |
|---|---|
| R-1 `local` 派发 | **通过**：日志 `test carrier=local：unit/andops（本地执行，cwd=…）`，未启容器，产出同构 `summary.json` + `report.md`（`test-reports/local-carrier-attempt/` 留档） |
| R-2 指纹 | **通过**：local 证据 `code_fingerprint=527b54d…` 与同一棵树引擎现算一致 |
| R-1 结论（跑通） | **不通过**：目标机为**执行机薄基线**（无 `pytest`、无 `npm`），`python3 -m pytest` 直接报 `No module named pytest` → unit 证据 `status=fail`（`junit 缺失（runner rc=1）`） |

**结论**：`carrier: local` 的**派发**已可用，但它要求执行机具备项目工具链；而 `./norms/AGENTS-deploy.md` 的执行机是**薄基线（[禁止] 本地项目工具链）**，二者冲突。故本仓 `andops` 单位**保持 `shared-runner`**（工具链在 runner 镜像里）；`local` 仅适用于"自带工具链的机器"（如开发机），且必须在声明面显式声明。该冲突另立台账项派发，不在本 change 修。

## 下游承接项

- 5.2 勾掉后 → 本迭代证据随分支提交 → `and-feature-qualify` 准出 → `and-feature-admit` 归档 `closeout-chain-gaps`；
- `test --async` 不产出 `summary.json`（台账 F-03 邻域）不在本迭代修，另行派发。

## 填写规则

本文件收技术决策与取舍，逐条标注覆盖的 R 标识；不复述需求正文、不写任务清单。
