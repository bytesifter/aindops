# Proposal

## Why

入口的迭代目录解析（声明制）已在解析器落地，但**缺显式迭代入参**，解析唯一入口仍是 `--branch` 的后缀匹配：

- `deploy/deploy.sh:344-409` 的 `iter_dir()` 已实现声明制形态——页脚无 `**分支**` 行且目录名唯一命中即放行（`:377-395`），页脚声明分支且不符则 fail-closed；
- 但解析的**唯一输入**是分支（`evidence_root()` 只看 `--branch` 与环境 `EV_ROOT` / `EV_LATEST`），入口没有「指认迭代」的参数（usage `:27-37` 无此项）；
- 于是两类场景只能靠改分支名或补页脚临时对齐：① 分支名与 `<feat_dir>` 不一致（多段分支归一有损、分支重命名）；② 多个页脚无 `**分支**` 行的候选目录并列时，解析器明确记「声明制无法消歧」（`:397-400`）。
- 台账 F-02 已记录该根因：声明制未落到落盘面，临时对齐不留下可复核的声明。

## What Changes

- 入口 `test` 动词增 `--iteration <目录名>`：显式钉住证据根，**只影响证据根解析**，不参与 `ns` 派生（`ns` 恒由 `--branch` 派生）。
- `iter_dir()` 增按名精确解析路径：目录名 [必须] 符合 `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>` 形态且在 `dev-notes/feature/` 下存在；未命中 / 形态非法 → fail-closed，不回落。
- 解析优先级显式化：`--iteration` > 双段显式 `EV_ROOT` / `EV_LATEST` > `--branch` 派生；生效时向 stderr 明示命中目录（可复核）。
- 规范 §一 `test` 动词面补 `--iteration` 与优先级口径；证据形状仍以 `norms/flow/AGENTS-test-flow.md` §1.2 为准（不在本 change 改判据）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无——入口入参面扩展，证据判定口径不变）

## Impact

- `deploy/deploy.sh`（`usage()`、`verb_test` 入参解析、`iter_dir()` 按名解析、`evidence_root()` 优先级）
- `deploy/tests/entry-contract.test.sh`（组 (14) 证据根钉目录 + 新增按名解析用例）
- `norms/flow/AGENTS-deploy.md`（§一 `test` 动词面）
- 台账承接：F-02（`align-entry-iteration-parse`）

## 上游引用

- 迭代身份声明制：`norms/core/AGENTS-docs.md` §1.8（页脚 `**批次**` + `**change 清单**`；`**分支**` 行已删除）
- 证据根与证据形状：`norms/flow/AGENTS-test-flow.md` §1.2
- `ns` 派生身份链：`norms/flow/AGENTS-deploy.md` §3.1
- 入口能力与动词面：同文件 §一
- 先例：`scope-iteration-gates`（迭代解析面收窄）、`fix-norms-root-arg`（参数口径修正）

## 触碰路径

```text
deploy/deploy.sh
deploy/tests/entry-contract.test.sh
norms/flow/AGENTS-deploy.md
```
