# 台账证据列审计（2026-12-10）

- 命令：`python skills/_shared/scripts/ledger/ledger.py evidence-audit --root <repo>`
- 判据：`skills/aind-workitem-register/references/ledger-standards.md` §三（证据锚 = 仓根相对路径 / commit；四态 = fresh / partial / broken / unverifiable）
- 范围：`dev-notes/issues.md` / `backlog.md` / `milestones.md` / `tasks.md` 开放表；M / T 只作对照，本轮不改（用户口径：只做需求与问题）

## 一、四态汇总

| 册 | 开放行 | fresh | partial | broken | unverifiable |
|---|---|---|---|---|---|
| F（问题） | 25 | 15 | 5 | 3 | 2 |
| D（需求） | 6 | 0 | 5 | 0 | 1 |
| M（里程碑，对照） | 5 | 3 | 2 | 0 | 0 |
| T（任务，对照） | 4 | 1 | 0 | 0 | 3 |

- `fresh` 15 条基本为本轮新登记 / 本批派发行（F-189..F-204 中的多数）。
- F 册 `broken` 3 条（F-13 / F-37 / F-57）与 D 册 `partial` 5 条，均为**旧路径 / 历史引用**；其中 F-13 / F-37 / F-57 整行无可定位锚，属真实待修。
- `unverifiable` 34 条为纯文字证据或只含 commit / 通配符；按切断面口径（注册日 ≥ 2026-12-10 才断言）不阻断，后续新行由 checker 拦住。

## 二、待修清单（master 侧 `update` 事件）

| 编号 | 现证据问题 | 修正方向 |
|---|---|---|
| F-13 | `.opencode/machines/active`（宿主面已迁 `.dsh/`）、`machines/<名>.env`（通配符） | 改 `.dsh/machines/active` / `.dsh/machines/<名>.env`；`verify-standards.md` 补 skill 路径前缀 |
| F-37 | `norms/AGENTS-priority.md:110`（文件在 `norms/flow/`） | 改 `norms/flow/AGENTS-priority.md:110` / `:133` |
| F-57 | `skills/and-article-validate/*`（skill 已更名 `aind-*`） | 改 `skills/aind-article-validate/cache.py:70-81` / `engine.py` / `SKILL.md` |
| F-156 | `norms/AGENTS-code.md:96`（文件在 `norms/team/`） | 改 `norms/team/AGENTS-code.md:96` |
| D-30 | `norms/AGENTS-skill.md:4` 等（文件在 `norms/core/`） | 改 `norms/core/AGENTS-skill.md` 并避免逐行断言 |
| D-43 | `.dsh/andops.yaml:1`（声明面已更名 `aindops.yaml`） | 改 `.dsh/aindops.yaml:1` |
| D-51 | `docs/technical/mode-system.md`（已迁目录）、`mode-system/README.md`（缺前缀）、过期 `runs/*` | 改 `docs/technical/mode-system/README.md` / `dev-notes/governance/20261126-142045/report.md` |

## 三、保留项（不做机械替换）

- **F-147 / F-148 / F-197 / D-45**：旧名（`and-*`）或通配符（`skills/and-*/`）是**被描述对象本身**（路径形态不一致 / 旧链接 / 计数口径），改成新名会篡改证据语义；这些行另含至少一个有效锚，`evidence_pointer_ok` 通过。
- **D-49**：`learning/`、`openspec/specs/...` 是**外部项目（myllm-example）路径**，不是本仓路径；保留为文字引用，不改写成仓根路径。
- 存量行不做「全表刷证据」：按 `EVIDENCE_ENFORCED_SINCE` 只对新行硬断言，避免为过 checker 制造虚假锚。

## 四、回填结果（master 侧 `update`，2026-12-10）

- 已发 7 条 `update` 事件（事件流 + 投影同笔提交并推送）：F-13 / F-37 / F-57 / F-156 / D-30 / D-43 / D-51。
- 回填后复核（新 checker 对 master 根）：
  - F 册 25 行：**19 fresh / 4 partial / 0 broken / 2 unverifiable**（回填前 15 / 5 / 3 / 2）。
  - D 册 6 行：**3 fresh / 2 partial / 0 broken / 1 unverifiable**（回填前 0 / 5 / 0 / 1）。
  - `precommit` 双绿。
- 剩余 `partial` 行均为**保留项**（F-147 / F-148 / F-197 / F-202 / D-45 / D-49）：旧名 / 通配符 / 外部项目路径是证据对象本身或其说明，不构成真实断裂；每行至少一个有效锚。
- 证据面唯一未闭合项：`unverifiable` 3 行（F 册 2 行 / D 册 1 行，纯文字证据无可定位锚），按切断面口径不阻断，后续新行由 checker 拦住。

**最后更新**：2026-12-10
**版本**：0.1
