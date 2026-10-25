# Tasks: fix-entry-test-contract

> 修复节奏沿 master `fix(deploy):` 先例：每个缺陷一组，契约守卫先行、实现随后、组内自带验证。
> 实施修正（见 design 决策 5）：systest glob 不扩（runner 容器无 kubectl，契约测试宿主侧必败），契约测试挂 e2e 演练末步执行。

## 1. e2e 证据布局归位

- [x] 1.1 契约守卫先行：`deploy/tests/entry-contract.test.sh` (6) 断言由 `latest/e2e/andops/summary.json` 归位为 `latest/e2e/summary.json`；验证：文件内 grep 确认断言路径无 app 段 ✓（L74 断言已归位，无 andops 段残留）
- [x] 1.2 实现：`deploy/deploy.sh` `evidence_emit` 落点按层特判——e2e 落 `latest/e2e/`（无 app 段），unit / systest 维持 `latest/<层>/<app>/`（新增 `$8=app` 参数，默认 andops，summary.json 内 app 字段保留）；验证：`bash -n deploy/deploy.sh` 通过，契约测试 (6) 断言与实现路径一致 ✓

## 2. unit 载体覆盖恢复（双 Job）

- [x] 2.1 `job_run` 参数化镜像与容器脚本（签名扩为 $4=image $5=script，前置 `job_image_for` / `job_script_for` 助手与单引号容器脚本常量，YAML args 经 `script_indent` 缩进装配）；验证：`bash -n` 通过 ✓
- [x] 2.2 `evidence_emit` 参数化 app；unit python Job 扩为多目标 pytest（`skills/_shared/tests` + `skills/and-article-validate/tests`，单 junit，计数逻辑零改动）；`verb_test` 重写为 per-app 循环（unit=[andops cli] / systest=[andops]，`--app` 可选过滤，rundir `runs/<ts>-<fp7>/<layer>/<app>`，any_fail 聚合）；验证：`bash -n` 通过 ✓（目标机 counts 求和归 4.2 全链验证）
- [x] 2.3 unit node Job（app=cli）：`npm ci` pre-flight（失败写 `runner rc=2`）→ `npm run build` → `node --test --test-reporter=junit --test-reporter-destination=/out/junit.xml --test-reporter=spec --test-reporter-destination=stdout test/*.test.mjs`；`verb_test` 接入 rc=2 → `not_executed` + reason 判定（诚实判定五关，rc=1 仍为 fail；not_executed 仅记账不阻断，由 G3 门禁裁决）；验证：`bash -n` 通过 ✓（目标机证据产出归 4.2）
- [x] 2.4 runner-node 镜像消费闭环核对：`RUNNER_NODE_IMAGE` 由「仅 check 检查」变为被 unit cli Job 实际引用（`job_image_for` L261）；验证：deploy.sh 内 grep `RUNNER_NODE_IMAGE` 命中 Job 镜像引用处 ✓
- [x] 2.5 CLI 存量缺陷修复（人判扩面，见 design 决策 7）：`cli/src/commands.ts` 三处 preflight/readRegistry 倒挂对调（init / update 单项 / update --all）；验证：本地 build + 目标用例（`ANDOPS_HOME 不可写时在部署前失败`）单跑通过 ✓（目标机全量重跑归 4.2——代码指纹变更后 unit 双 Job 均须重出证据）

## 3. 契约测试入链（e2e 宿主侧挂载）

- [x] 3.1 `entry-contract.test.sh` 瘦身 + 挂载适配：删 (4) unit 重执行块（自举语义由真实 unit 层覆盖，见 design 决策 5），保留 (1)(2)(3)(5)(6)；(6) 调用加 `AM_CONTRACT_GUARD=1` 防递归；cleanup 扩删自身证据沙箱（`dev-notes/test-reports/${BRANCH}/`，case 守卫防覆盖场景误删）；头部场景注释同步（宿主侧挂载 + GUARD，去 spec 引用）；验证：`bash -n deploy/tests/entry-contract.test.sh` 通过 ✓
- [x] 3.2 挂载点：`deploy.sh` e2e 演练末步宿主侧调用 `deploy/tests/entry-contract.test.sh`（演练全过且 `AM_CONTRACT_GUARD` 为空时执行，失败 reason=「演练步失败：entry-contract」）；systest glob **不扩**（runner 容器无 kubectl）；验证：`bash -n` 通过 ✓（随 e2e 实际执行归 4.2）

## 4. 文档与全链验证

- [x] 4.1 `deploy/README.md` 载体段补记：unit 双 runner（python 跑 pytest 双目标 / node 跑 CLI 套件 + npm ci 前置 rc=2 语义）、e2e 末步宿主侧契约校验（GUARD 防递归）；验证：README 表述与 deploy.sh 行为一致 ✓
- [x] 4.2 全链验证：经本轮 qualify 目标机链路执行 unit（andops + cli）/ systest / e2e，证据落 `dev-notes/test-reports/<feature>/latest/` 契约布局且 G3 门禁可解析；验证：`worktree_merge_check.py` 对本分支试跑证据解析通过、三份 summary 均为契约路径 ✓（2026-10-25 22:04 全链 pass：unit/andops 148/148、unit/cli 100（98+2 skip）、systest 16/16、e2e pass（演练六步 + 宿主侧契约测试），指纹 29e0916=db29f27；实施期三轮运行时修复见 design 决策 7/8——cli preflight 倒挂（人判扩面）、junit 双口径、ENTRY_PATH 绝对化）

## Workflow follow-up

- 随本分支（feature/remove-specs）的 qualify 收口提交并推送（与 remove-specs / converge-openspec-workbench-norms 同轮出证据）。
- 准入合并与归档经 and-feature-admit（三 change 一并，本 change skip_specs 已声明）。

**最后更新**：2026-10-25
**版本**：1.1
