# 测试计划 remove-specs

- 时间：2026-10-25 14:52:00（v1.1 改版：2026-10-25）
- 应用：andops（部署域已落：unit 层两应用 = andops（仓库运行时）+ cli（CLI 套件）；systest / e2e 单位 = 项目，见 `./norms/AGENTS-test.md` §3.2）
- 分支：feature/remove-specs
- 档位（profile）：delivery
- 关联 change：本分支携带 3 个 change——`remove-specs`（27/27，档位 2 判据命中者，本计划主锚定）、`converge-openspec-workbench-norms`（9/9，任务行为纯规范 / 文档类，档位 1，G3 不适用）、`fix-entry-test-contract`（9/10，档位 2：任务 4.2「全链验证」即本轮 qualify 的执行内容，G3 试跑过后勾选随证据提交——该顺序经人判放行，非 apply 未完成）
- 环境：`.opencode/andops.yaml` 声明 `env: "auto"`（v1.0 时的 skip 前提已失效：master 已并入部署域 add-deploy-domain）→ 环境层**适用**，三层全跑；目标机取机器声明面 `machines/active`（101：HOST=192.168.56.101，SSH root，本地 registry 192.168.56.101:5000）

## 决策摘要

v1.0 按 `env: skip` 只计划了单元层；master 并入部署域后 `.opencode/andops.yaml` 已改 `env: "auto"`，本轮升级为**完整三层验证**，并新增 `fix-entry-test-contract` 的验证对象——入口三层契约修复（e2e 证据落 `latest/e2e/` 无 app 段、unit 双 Job 恢复 andops+cli 覆盖、入口契约测试挂 e2e 宿主侧）。remove-specs 本体（13 份 spec 删除、守卫四面化、宪法 §六.9/§六.8 重写）与 converge（工作台体例正典化）的验证重点不变，随本轮证据一并收口。

## 分层映射与通过标准

| 层 × 应用 | 入口动词 | 是否验证 | 通过标准 |
|-----------|---------|---------|---------|
| 单元 × andops | `test --layer unit --branch <分支>`（python Job：pytest 双目标 `skills/_shared/tests` + `skills/and-article-validate/tests`，单 junit） | 需要 | 全过零失败零错误（≈148 用例），证据 `latest/unit/andops/` |
| 单元 × cli | 同一命令的 node Job（`npm ci` → `npm run build` → `node --test` junit reporter） | 需要 | 全过零失败零错误（≈100 用例）；`npm ci` 前置失败 → `not_executed` + reason（记账不阻断，由 G3 裁决），证据 `latest/unit/cli/` |
| 系统内 × andops | `test --layer systest --branch <分支>` | 需要 | 16 个 shell 套件全 rc=0，证据 `latest/systest/andops/` |
| 端到端 × 项目 | `test --layer e2e --env <活跃环境> --branch <分支>` | 需要 | 演练全动词（build→up→check→smoke→recycle×2）过 **且** 宿主侧入口契约测试过（`AM_CONTRACT_GUARD=1` 防递归）；证据 `latest/e2e/`（无 app 段） |

## 覆盖取舍

- 2N+1 覆盖：N=2（unit 应用 andops / cli）→ 2+2+1 = 5 份证据；全部经**入口动词**产出（skill 内不自跑任何层、不本地兜底）。
- **入口契约修复的直接验证点**：① e2e 证据落 `latest/e2e/summary.json`（G3 门禁 `worktree_merge_check.py` 可解析—— producer/gate 闭环）；② `latest/unit/{andops,cli}/` 双证据落位（RUNNER_NODE_IMAGE 实际被消费）；③ systest 维持 16 套件（glob 不扩）而契约测试随 e2e 末步执行（(6) 断言校验 `latest/e2e/` 布局 = 缺陷回归守卫）。
- remove-specs / converge 的风险点（守卫四面化判定行为、规范锚正确性）沿用 v1.0 判定：unit 层覆盖充分（pytest 双目标 ≈148 用例含四面正反例）。
- **静态检查不计入测试计数**：`check_norms.py`、`openspec validate`、`check_skill_copy_sync.py`、`bash -n` 等作为附加检查记入证据 `report.md`，不计入 `summary.json` 计数桶。
- 顺序与偏序：unit（先于构建，失败即停）→ build/up → systest → e2e（唯一权威：`skills/_shared/references/verification-pipeline.md`）；执行机本地 bash 显式 git-bash 路径（`D:\Program Files\Git\bin\bash.exe`）。

**最后更新**：2026-10-25 ｜ **版本**：1.1
