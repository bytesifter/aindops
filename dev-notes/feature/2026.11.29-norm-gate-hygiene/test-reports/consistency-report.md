# 一致性核对：行尾策略（change `add-eol-policy` / 台账 F-26）

## 1. 策略面

- 新增 `.gitattributes`（仓库根），提交 `2d236fdf`：
  - `* text=auto eol=lf`——文本一律 LF 入库、检出亦为 LF。
  - 二进制后缀 `*.png` / `*.jpg` / `*.jpeg` / `*.gif` / `*.ico` / `*.zip` / `*.gz` / `*.pdf` → `binary`（`-text -diff -merge`）。
- 属性生效实证（2026-11-29 本树）：
  - `git check-attr text eol -- skills/_shared/data_plane.py` → `text: auto`、`eol: lf`
  - `git check-attr text -- articles/a.png` / `docs/b.pdf` / `docs/b.zip` → `text: unset`（binary 宏生效；路径不存在亦可查）
- 解析面已无告警：`.gitattributes` 不支持行内注释，本轮首版写成行内注释被 git 判 `# is not a valid attribute name`，已改为整行注释 + 裸模式行，复检零告警。

## 2. 二进制名单实例数（任务 1.2）

| 后缀 | 仓内跟踪文件实例 | 处置 |
|---|---|---|
| `png` / `jpg` / `jpeg` / `gif` / `ico` | 0 | 文件内标「预置（当前无实例）」 |
| `zip` / `gz` | 0 | 同上 |
| `pdf` | 0 | 同上 |

判据：`git ls-files` 全扫 7354 件（含本轮新增 2 件），逐后缀匹配计数为 0；名单按「明确会引入」预置，每条带说明注释。

## 3. 索引归一（任务 2.1 / 2.2 / 2.3）

- `git add --renormalize .` rc=0；**未产生任何既有文件的行尾变更**——暂存面仅 `.gitattributes`（新增）与 `tasks.md`（勾选），即索引面原本已全 LF，无待归一内容。
- 内容级差异复核：`git diff --cached --ignore-cr-at-eol` 对既有文件为空（归一前后内容一致）。
- 索引面终态：`git ls-files --eol` 全量 7354 件，`i/crlf = 0`。
- 工作区终态：`git status --porcelain` 为空（无行尾引发的脏面）。

## 4. 三列读面（任务 3.1）

| 项 | 实测值 |
|---|---|
| 跟踪文件总数 | 7354 |
| 索引面 `i/crlf` | 0 |
| 工作区 `w/crlf` | 6923 |
| 工作区 `w/lf` | 19（本轮新建 / 重新检出的文件） |
| 属性列 `text=auto eol=lf` | 7354（全量命中） |

- 文本类 20 份抽样：索引全 `i/lf`、属性列全 `text=auto eol=lf`；工作区多数仍 `w/crlf`。
- **为什么工作区仍是 `w/crlf`**：存量检出是在 `.gitattributes` 之前落到磁盘的；`eol=lf` 只在下一次检出时生效，`git checkout -- .` 与 `git checkout-index -f -a` 对「内容等价」的文件是空操作。
- **单文件实证（策略确实生效）**：删除 `skills/_shared/data_plane.py` 后 `git checkout -- <file>`，该文件由 `w/crlf` 转为 `i/lf w/lf`，工作区 `w/crlf` 计数 6924 → 6923。证明连续重新检出即可全量转 LF，且不改内容。
- 二进制 3 份抽样：仓内无二进制实例（见 §2），改以 `git check-attr` 对三条后缀路径取证（`text: unset`），实例抽样记 **N/A（无实例）**。

## 5. 内容不变（任务 3.2）

- `git diff --ignore-cr-at-eol --stat` 为空。
- `git status --porcelain` 为空。
- 结论：本轮零内容变更，只有策略声明面新增。

## 6. 六检查器（任务 4.1）

`check_norms.py` / `check_norm_map.py` / `check_core_snapshot.py` / `check_docs.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 六条命令均 rc=0。

## 7. 迁移说明（任务 3.3，不改他人工作区）

1. **旧 clone 如何采纳 LF**：重新检出即可（`git rm --cached -r . && git reset --hard`，或重新 clone）。不重写历史、不改远端对象，索引面本就全是 LF，因此无需重跑任何提交。
2. **编辑器保存 CRLF 的反馈**：`eol=lf` 生效后，用强制 CRLF 的编辑器保存文件会立刻显示为「已修改」——这是策略在示警，不是脏；按 LF 保存即消失。
3. **不重写历史**：无 `filter-branch`、无重写式 rebase；本轮 `git add --renormalize` 也未产生既有文件的索引变更。

## 8. 边界复核（任务 4.2）

- 本 change 的改动集 = `.gitattributes`（新增）+ `openspec/changes/add-eol-policy/tasks.md`（勾选）+ 本证据件（`dev-notes/feature/2026.11.29-norm-gate-hygiene/test-reports/consistency-report.md`）。
- 未触碰 `.gitignore`，无历史重写痕迹。

**最后更新**：2026-11-29
**版本**：0.1.0

## 9. 版本锚复位（change `normalize-skill-version-anchor` / 台账 F-123）

- 形态断言已落 `check_skill_contracts.py`（`_VERSION_RE = ^[0-9]+\.[0-9]+\.[0-9]+$`），四态用例（合法 / 首点 / 两段 / 四段 / 缺字段）五条归入 `test_check_skill_contracts.py`；`python -m pytest skills/_shared/tests/test_check_skill_contracts.py -q` = 43 passed。
- 复位范围：`skills/and-*/SKILL.md` 25 份，只去前导点、数字不动（`.0.4.1` -> `0.4.1`）；3 份合法值（`0.14.0` / `0.4.0` / `0.2.0`）零改动。
- 逐份对拍（两树 56 份）：合法 `x.y.z` = **56**，非法 = **0**。
- 镜像同步：`local_copy_sync.py` mirrored=28；`check_skill_copy_sync.py` rc=0；`.dsh` 侧 `^version: \\.` 命中 0。
- 断言先红后绿：实现断言后 `check_skill_contracts.py` 报 25 份畸变（预期），复位后 rc=0。

**最后更新**：2026-11-29
**版本**：0.1.1
## 10. 引擎取根统一（change `align-fingerprint-scheme-replica-root` / 台账 F-173）

- 新增 `skills/_shared/repo_root.py`：`resolve(anchor)` 次序 = git 工作树边界 -> 沿父链找 `norms/agents-defaults.yaml` -> None；新增用例 `test_repo_root.py` 四态（git / 仅 marker / 皆无 / anchor 为文件）。
- 两处调用方改委托：`worktree_merge_check._defaults_root()`（`FINGERPRINT_EXCLUDES` 取根）与 `declaration_root._repo_root()`（`_MODULE_ROOT` 降为最后兜底）。
- 修前 / 修后对拍（本树实测）：

  | 面 | 修前 scheme | 修后 scheme |
  |---|---|---|
  | 源 `skills/_shared/` | `aeba16f6acd1` | `aeba16f6acd1` |
  | 分发 `.dsh/skills/_shared/` | `0adb34168f2f`（兜底清单） | `aeba16f6acd1` |

- 分发面假告警消失：修前每次加载副本打印 `[declaration-root] 未读到 norms\\agents-defaults.yaml，回落内置兜底清单`；修后副本 `_repo_root()` = 仓根，无告警。
- 口径未变（[禁止] 去重在本 change 生效）：`FINGERPRINT_EXCLUDES` 仍为声明清单原样（含重复 `tasks.md`），`fingerprint_scheme()` 仍为 `aeba16f6acd1`，与仓内 186 份存量证据一致。
- 用例：`pytest skills/_shared/tests/test_repo_root.py skills/_shared/tests/test_worktree_merge_check.py skills/_shared/tests/test_declaration_root.py -q` = 186 passed（含两条分发面回归：临时仓 + `.dsh/skills/_shared` 副本 import）。
- 镜像：`local_copy_sync.py` mirrored=6；`check_skill_copy_sync.py` rc=0。

**最后更新**：2026-11-29
**版本**：0.1.2
## 11. 规范迁移记录清点（change `audit-migration-logic-in-norms` / 台账 F-108）

- 判据落条：根 `AGENTS.md` §六.6 增「一次性迁移记录」判据（动作方法 [禁止] 收进 norms；约定后果与文件修订记录保留），页脚 2026-11-29 / 4.16。
- 清点面：`norms/` 全量（core 25 / flow 8 / team 14 + `agents-defaults.yaml` + `retired-names.yaml`），检索面 = `考古` / `迁移` / `退役` / `拆除` / `回填` / `还原` / `搬移` / `存量边界`，设计附录 18 行逐条复核。
- 动作项 7 处全部完成：

  | # | 位置 | 处置 | 结果 |
  |---|---|---|---|
  | 2 | `AGENTS-docs.md` §1.8 历史迭代目录 | 改写为冻结形态 | 保留类型要素（身份锚 / `legacy/` / `test-reports/` / 空迭代不回填），去时点与还原方法细目 |
  | 3 | 同上 `:155` 存量地层考古收敛 | 删除 | 旧树路径 / 守恒核对 / 映射留痕叙述清零 |
  | 4 | 同上 `:155` 无主文档处置 | 抽出独立条 | 常驻规则保留 |
  | 5 | 同上 `:155` 回落收容退役 | 删除 | 现行结论（`EV_ROOT` 临时面）已在 `AGENTS-test-flow.md` §1.2 |
  | 6 | 同上 `:155` 下游迁移指引 | 删除 | 本仓方法已由历史迭代 `test-reports/` 留痕 |
  | 7 | `agents-defaults.yaml` layout 注释 | 改写 | 去时点与「原分支全 ref + merge 哈希 + 认领键清单 + 互引失效注记」 |
  | 10 | `AGENTS-test.md:96` | 删迁移括注 | 改为「约定出处」，保留 team 层为来源 |

- 复核不改 11 处（版本记录段 4 处按 D1 边界保留；`norm-ownership-contract` 3.x BREAKING 条原文已含「由 `and update` 一次性迁移」指针，判「已具备」未改；下游现行指引 `AGENTS-openspec.md` §4.3 保留；其余为约定后果）。
- 时点叙述清零：三处已改写文件 `2026-11-08` / `2026-11-13` 命中均 0。
- 边界：版本记录段 4 件、`AGENTS-openspec.md` §4.3、`retired-names.yaml`、`openspec/changes/archive/` 与 `dev-notes/` 全部零改动（`git status --porcelain` 为空）。
- 机械：六检查器全绿（修改面含 `norms/` 与根 `AGENTS.md`；`check_norm_map` 成员 48 / 地图 48；`check_core_snapshot` 19 件对拍通过）。
- `openspec/config.yaml` 的 `context` 无时点叙述（`2026-11` 命中 0），身份锚 token 保留，未改。

**最后更新**：2026-11-29
**版本**：0.1.3
## 12. change↔代码一致性核对（qualify 步骤 4）

- 核对对象（本步重取）：dd-eol-policy、
ormalize-skill-version-anchor、lign-fingerprint-scheme-replica-root、udit-migration-logic-in-norms
- 判定档位：delivery
- **可复核 CRITICAL 数：0**
- 逐条判定依据：

| change | 声明的交付 | 代码 / 文件证据 | 结论 |
|---|---|---|---|
| dd-eol-policy | 行尾策略声明 | .gitattributes:5（* text=auto eol=lf）、:10（*.png binary） | 一致 |
| 
ormalize-skill-version-anchor | 56 处复位 + 形态断言 | 两树 56 份 SKILL.md 审计：合法 56 / 非法 0；check_skill_contracts.py 的 _VERSION_RE 与五态用例在档 | 一致 |
| lign-fingerprint-scheme-replica-root | 单原语取根 | skills/_shared/repo_root.py 存在；worktree_merge_check.py:423 / :426 / :706 均走 epo_root.resolve | 一致 |
| udit-migration-logic-in-norms | 判据落条 + 清点改写 | AGENTS.md:152 含「一次性迁移记录」判据；
orms/ 内 2026-11-08 命中 0 | 一致 |

- **WARNING（记账，继续）**：台账 F-123 行记「28 份 / 56 处」畸变，实测为「25 份 / 50 处」（位置：dev-notes/issues.md F-123 行；已随本迭代证据件 §9 记因）。处置去向 = nd-workitem-register 更正行内口径，不阻断本闭环。
- **SUGGESTION（记账，继续）**：
orms/core/AGENTS-docs.md 的「考古」字样仍出现于身份锚 token「考古还原，非当期产物」（属类型定义字面，非迁移叙述）；无需动作。
- 报告定位：本文件即 	est-reports/consistency-report.md；[禁止] 作为 admit 门禁输入（门禁只消费 summary.json）。

**最后更新**：2026-11-29
**版本**：0.2.0