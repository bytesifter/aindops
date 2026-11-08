# 单元层测试报告 —— declare-registry-ui-surface

> 对象：**四闭合守卫** `tests/registry-ui-surface.test.sh`（新增）+ 既有守卫（DAG / 镜像名）+ 全量语法 + 契约 + 规范一致性 + 副本同步。
> 编排机：Windows（Git for Windows bash，`GNU bash 5.3.15`）；日期：2026-10-17。

## 用例与结果

| 项 | 方法 | 用例数 | 通过 | 失败 |
|----|------|-------|------|------|
| 四闭合守卫（声明 / 构造 / 能力单元 / 判定 / 播报 / 镜像清单） | `tests/registry-ui-surface.test.sh`（6 项正向断言） | 6 | 6 | 0 |
| 四闭合守卫·负向 | 同上（注入跨源构造、删除判定项 → 守卫必须失败） | 2 | 2 | 0 |
| 供给 DAG（含新单元与依赖边） | `tests/provision-dag.test.sh`（10 能力；`ensure-registry-ui` 存在且晚于 `ensure-runtime`） | 3 | 3 | 0 |
| 组件镜像名一致性（含新增 UI 条目） | `tests/image-name-align.test.sh`（10 个组件镜像） | 3 | 3 | 0 |
| 不变量地板 | `tests/floor.test.sh` | 13 | 13 | 0 |
| 不变量（P3/P4/P5） | `tests/invariants.test.sh` | 11 | 11 | 0 |
| 脚本语法 | `bash -n`（`skills/**` + `.opencode/skills/**` 的 `*.sh` / `*.env`） | 64 | 64 | 0 |
| 契约 | `openspec validate declare-registry-ui-surface` | 1 | 1（valid） | 0 |
| 规范一致性 | `python skills/_shared/tests/check_norms.py .` | 1 | 1（errors=0, warnings=0） | 0 |
| 副本同步 | `and update --yes` 后 `diff -rq skills/and-machine .opencode/skills/and-machine` | 1 | 1（IDENTICAL） | 0 |

**合计：用例 105，通过 105，失败：0。**

## 覆盖率

- **四闭合的每一环均有确定性断言**：声明（provision 传递 + 机器 env 声明该键）、构造（同源代理；直连模式即失败）、能力单元（`ensure-registry-ui` 与 `pre`）、判定（`PASS` 分支必须绑定同源取目录，杜绝"仅活性"）、播报（同一端口常量 + 就绪/未就绪双分支）、镜像清单（收录且 pin）。
- **负向用例**证明守卫能捕获两条真实回归路径：退回直连模式、删除判定项。
- **镜像清单**新增 UI 条目后，既有组件镜像名映射守卫自动覆盖（10 条全绿），未引入漂移。

## 关键风险

1. **[低] 守卫对代码形态的依赖**：`(d)` 以 `"registry-ui" PASS … v2/_catalog` 形态断言"功能性判定"，属有意收紧（防退化为活性判定）；重构该行需同步守卫。
2. **[低] 守卫为实例级**：通用判据（"还有没有别的未声明表面"）不在确定性校验内，依 `base-definition` 交 AI 裁决——已在 `design.md` D8 显式声明为已知覆盖边界。
3. **[低] `observe-readonly.test.sh` 本轮未执行**：其依赖目标机 `101`，与并行运行的真机供给验收争用同一台机器，为避免污染证据顺延至集成/端到端层核对。

## 本轮复跑（收尾 6.2–6.4 前，2026-10-17）

真机验收前复跑确定性门禁，确认工作区无漂移：

| 项 | 本轮实测 | 结果 |
|----|----------|------|
| `tests/registry-ui-surface.test.sh` | 8 项（6 正向 + 2 负向） | 全 PASS |
| `tests/invariants.test.sh` | 11 | pass=11 fail=0 |
| `tests/floor.test.sh` | 13 | pass=13 fail=0 |
| `tests/provision-dag.test.sh` | 套件级 | PASS |
| `tests/image-name-align.test.sh` | 套件级 | PASS |
| `tests/prepare-configure-contract.test.sh` | 套件级 | PASS |
| `tests/observe-readonly.test.sh` | 套件级 | PASS（补跑上轮顺延项） |
| `bash -n`（`skills/**` + `.opencode/skills/**` 的 `*.sh` / `*.env`） | 66 个 | 失败 0 |
| `diff -rq skills/and-machine .opencode/skills/and-machine` | — | IDENTICAL |
| `check_norms.py` / `check_skill_copy_sync.py` / `check_declaration_keys.py` | — | 均 exit 0 |
| `openspec validate declare-registry-ui-surface` | — | valid |

结论：与上轮一致，未出现回归；上轮顺延的 `observe-readonly.test.sh` 已补跑通过。

## 合并后复跑（本轮准出，2026-10-18）

> 依据「先合再验」：下列为**同步主干后**（merge `96978ed`）在合并后内容上的复跑结果；上文原始记录保留。

| 项 | 结果 |
|----|------|
| `and-machine-manage` 6 个测试 | 全绿（floor 13/13 · image-name-align 3/3 · invariants 11/11 · provision-dag 3/3 · registry-ui-surface 8/8 · prepare-configure-contract 6/6） |
| `skills/_shared/tests` 套件（pytest） | **84 passed** |
| 全量 `bash -n`（skills + `.opencode/skills`） | 66 / 0 失败 |
| 守卫 | 自引用 0 命中 · 残留 0 命中 |
| 规范一致性 | `check_norms` errors=0 warnings=0 |
| 副本同步 | `check_skill_copy_sync` 0 处不一致（`and update` 再生后） |
| 契约 | `openspec validate` ×3 全 valid |

**合计（合并后复跑）：失败：0。**

> 本层共 7 个测试：第 7 个 `observe-readonly`（真机只读性）首跑 FAIL（共享目标机上的并发写者）→ **复跑 PASS**；本层**终态 7/7 PASS**。详见 `dev-notes/test-reports/declare-registry-ui-surface/merge-resolution.md` §六。

**最后更新**：2026-10-18 ｜ **版本**：1.3
