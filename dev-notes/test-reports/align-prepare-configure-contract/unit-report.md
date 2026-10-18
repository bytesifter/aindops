# 单元层测试报告 —— align-prepare-configure-contract

> 对象：**契约守卫** `tests/prepare-configure-contract.test.sh`（新增）+ 既有守卫无回归 + 全量语法 + 契约 + 规范一致性 + 副本同步。
> 编排机：Windows（Git for Windows bash，`GNU bash 5.3.15`）；日期：2026-10-17。

## 用例与结果

| 项 | 方法 | 用例数 | 通过 | 失败 |
|----|------|-------|------|------|
| 契约守卫·准备段 | `tests/prepare-configure-contract.test.sh`（不吞失败 / 清单缺条目即 die / 「已具备」豁免） | 3 | 3 | 0 |
| 契约守卫·配置段 | 同上（稳定性校验行序先于破坏性动作） | 1 | 1 | 0 |
| 契约守卫·负向 | 同上（注入「吞失败」「校验后置」→ 守卫必须失败） | 2 | 2 | 0 |
| 不变量地板 | `tests/floor.test.sh` | 13 | 13 | 0 |
| 不变量（P3/P4/P5） | `tests/invariants.test.sh` | 11 | 11 | 0 |
| 供给 DAG | `tests/provision-dag.test.sh`（10 能力） | 3 | 3 | 0 |
| 组件镜像名一致性 | `tests/image-name-align.test.sh`（10 个组件镜像） | 3 | 3 | 0 |
| 四闭合守卫 | `tests/registry-ui-surface.test.sh`（6 正向 + 2 负向） | 8 | 8 | 0 |
| 脚本语法 | `bash -n`（`skills/**` + `.opencode/skills/**` 的 `*.sh` / `*.env`） | 66 | 66 | 0 |
| 契约 | `openspec validate align-prepare-configure-contract` | 1 | 1（valid，`skip_specs` 接受） | 0 |
| 规范一致性 | `python skills/_shared/tests/check_norms.py .` | 1 | 1（errors=0, warnings=0） | 0 |
| 副本同步 | `and update --yes` 后 `diff -rq skills/and-machine .opencode/skills/and-machine` | 1 | 1（IDENTICAL） | 0 |

**合计：用例 113，通过 113，失败：0。**

## 覆盖率

- **契约两条不变量各有确定性断言**：准备段"失败不得静默"覆盖 5 个 `prepare-*` 脚本的全部 `am_dl` 调用点（修复前守卫枚举出 **9 处吞失败 + 3 处清单缺口**）；配置段"校验先于破坏"以**行序**断言（修复前 `破坏 L56 < 校验 L99`，修复后 `校验 L62 < 破坏 L78`）。
- **负向用例**证明守卫能捕获两条真实回归路径：回填 `|| log` 吞掉失败、把破坏性动作挪到校验之前。
- **既有守卫无回归**：地板 / 不变量 / DAG / 镜像名 / 四闭合全部保持绿。

## 关键风险

1. **[低] 守卫依赖可识别的调用名**：断言基于 `am_dl` / `bl_cache_has` / `bl_satisfied` / `mt_stop_monitor` 等原语名与 `|| log` 形态；重构这些调用点需同步守卫（已在 `design.md` Risks 记录）。
2. **[低] 守卫为形态/实例级**：泛化判据（"还有没有别的段间契约缺口"）不在确定性校验内，交 AI 依 `base-definition` 裁决——已在 `design.md` D5 显式声明为已知覆盖边界。
3. **[低] `observe-readonly.test.sh` 未纳入本轮**：其依赖目标机 `101`，与本轮真机验收争用同一台机器，顺延至集成层核对。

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

**最后更新**：2026-10-18 ｜ **版本**：1.2
