# 迭代需求（2026.11.11 close-async-evidence）

- 分支：feature/close-async-evidence
- 批次：2026.11.11

## 需求清单

- R-1 collect 收证即派生：`test --collect` 产出 `summary.json` + `report.md`，G3 可按 `code_fingerprint` 寻址；`latest/` 只留双文件，原始 junit / rc.txt 归档 `runs/`
- R-2 wait 不掩盖失败：终态读域内 `rc.txt`；Job Complete 且 `runner_rc≠0` 时退出 1 并在 JSON 暴露 `runner_rc`，不得报成功
- R-3 e2e 缺省环境可跑：`test --layer e2e` 按「`--env` > `deploy/envs/` 唯一 `*.env` > 快速失败」解析；步骤空值不吞参数
- R-4 判定单一实现：同步与 collect 共用同一判定函数；单单位证据不被同轮其他单位失败污染

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 收证不派生则异步证据永不可寻址，异步链路不可用于准出 |
| R-2 | P0 | wait 假绿会让消费方只信退出码时静默放行失败（F-20 实测） |
| R-3 | P1 | 每轮按标准文本驱动 e2e 必失败（F-03 实测 11.1s） |
| R-4 | P1 | 同函数缺陷：聚合失败会污染后续单位证据状态，代价低但影响判定诚实性 |

## 判据摘要

- R-1：真机 collect 后 `latest/<层>/<单位>/summary.json` 六字段齐、`report.md` 存在、`latest/` 无裸 junit、`runs/` 有 rc.txt 与 junit。
- R-2：`Complete + rc.txt=1` → wait 退出 1、JSON `runner_rc=1`；域内无 rc.txt → 退出 0、`runner_rc=null`。
- R-3：无 `--env` 且 envs 唯一 → e2e 六步跑通；多 env 无 `--env` → 非零退出且报「缺 --env」；`--env` 指向不存在环境 → 快速失败。
- R-4：两单位「先败后过」→ 第二个单位 `summary.status=pass`；entry-contract 契约断言全绿。

## 下游承接项

- 继承 AndOps 规范的下游项目：需同步其 `deploy` 入口的 `wait` / `collect` 语义（wait 在 Complete + runner rc≠0 时退出码由 0 变 1；collect 收证即派生）。
- 是否 BREAKING：是。
- 归属下游 change：各下游项目自建（未立）。
