# 迭代需求：converge-fingerprint-exclude-face

- 分支：feature/converge-fingerprint-exclude-face
- 批次：2026.11.23

## 需求清单

- R-1 指纹排除面记账面出树：`tasks.md`（进度勾选）/ `lifecycle.json`（C 表运行时清单）/ `issues.md` / `backlog.md`（治理台账）四段进排除面——记账面变更不使既有证据指纹失效（F-93 / F-79）。
- R-2 排除面口径单一权威：排除段闭集唯一手写于 `norms/agents-defaults.yaml` 的 `fingerprint.excludes`，实现常量是它的投影（读取 + 内置兜底同值），parity 单测守卫分叉即红；`norms/AGENTS-test.md` §3.2 改为指针 + 语义判据（消除规范-实现两权威分叉）。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 台账 F-93 定级 P0（总分 69）：每轮准出多一轮全量重验（实测 ~49 分钟/轮）+ F-79 自指循环（两轮重取证实测）；不修则每次迭代都付费 |
| R-2 | P1 | 台账 F-93 证据列同条（分叉给两侧对拍埋二次漂移风险）；parity 守卫使漂移机械可见 |

## 判据摘要

- R-1：pytest `test_code_fingerprint_ignores_bookkeeping_files`——临时树内改四类记账文件指纹不变、改 `skills/` / `norms/` 指纹必变；引擎全量 127 用例 rc=0。
- R-2：pytest `test_fingerprint_excludes_parity_with_defaults`——默认值段与 `FINGERPRINT_EXCLUDES` 逐段相等；`python skills/_shared/tests/check_norms.py .` rc=0。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 分发目标项目 | 随分发继承新排除面与 parity 守卫；scheme 变更使目标项目存量证据 `incomparable`，收口前按新口径重取（重取即愈） | 否 | 无（随 `and update` 分发自然生效） |
