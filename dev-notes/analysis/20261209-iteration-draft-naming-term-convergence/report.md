# 迭代三件套起草报告：naming-term-convergence

- 执行入口：当前项目（`D:\code\andops\.agents\worktrees\naming-term-convergence`）
- `entry_fingerprint`：`branch=feature/naming-term-convergence` / `worktree=naming-term-convergence` / `host=LAPTOP-54A5IK37` / `session=N/A（宿主不支持会话映射）`
- 迭代标识：`feat_dir = naming-term-convergence` ← `dev-notes/feature/2026.12.09-naming-term-convergence/`
- 迭代页脚指针：批次 `2026.12.09`；`**change 清单**` = `disambiguate-carrier-term`、`decouple-article-thesis-wording`、`add-repo-pin-declaration-clause`；内容面 `mixed`
- 日期：2026-12-09

## 一、输入解析结果

| 输入 | 实况 |
|---|---|
| 迭代页脚 | 页脚完整（批次 / change 清单 / 内容面 / 分支四要素齐备） |
| change 工件 | 三个 change 均 `apply` 终态 `all_done`（23/23、9/9、11/11），`openspec validate` 三份全 valid |
| diff 范围 | **注意**：`git diff master...HEAD` 为空——本轮改动**尚未提交**（HEAD 与 master 无差异）；实际取自 `git diff master`（工作树 vs master 主干），规模 = 97 文件 / 485+ / 470− |
| 既有三件套 | 迭代目录内仅有 `README.md`；`requirements.md` / `design.md` / `test-plan.md` 均**不存在** → 按标准 §三可创建，无覆盖冲突 |
| 证据面 | 迭代 `test-reports/` 已含三份 change 级验收证据与 `fixtures/`（由 apply 阶段产出，非本 skill 生成） |

## 二、草案清单（本次创建）

| 文件 | 派生自 | R 编号 |
|---|---|---|
| `requirements.md` | 三个 change 的 proposal「What Changes」+ tasks 分组 | R-1…R-8（全迭代唯一） |
| `design.md` | 三个 change 的 design「Context / Decisions / Risks」 | D1…D10 |
| `test-plan.md` | change tasks 的验证项 + `git diff master` 面 | 覆盖取舍 / 分层表态 / 通过标准三段 |

R 编号与 change 归属对照：R-1…R-4、R-8 ← `disambiguate-carrier-term`（F-88 + D-08）；R-5 ← `decouple-article-thesis-wording`（F-188）；R-6、R-7 ← `add-repo-pin-declaration-clause`（D-48）。

## 三、冲突 / 建议增补

- **覆盖冲突**：无（原有三件套不存在）。
- **建议增补（不由本 skill 写入）**：
  1. 迭代 README 页脚可补一行「本迭代以**文本与标识符收敛**为主，证据面以 unit + systest 承载」——属 README 维护，非三件套。
  2. `requirements.md` 的 R-8（无跨项目迁移）是**约束型需求**，若后续准入侧认为「约束不入需求」，可降级为 design 的背景条目。

## 四、待确认的三行（分层表态——本 skill [禁止] 代选）

| 层 | 建议 stance | 建议理由（供参考，非正式 reason） |
|---|---|---|
| unit | 建议 `needed` | 889 条共享套件含台账 / 门禁 / 度量 / 契约守卫，正是本次改键与改措辞的直接回归面；改动已实测 889 passed |
| systest | 建议 `needed` | 六检查器逐个 exit 0 是「文本一致性」的唯一机械判别（快照对拍 / 副本同步 / 规范一致性 / 契约守卫 / 四册台账）；本迭代主风险正在文本面 |
| e2e | 建议 `not_needed`（须给正式 reason） | 本迭代不动部署面与工作负载，`build → up → check → smoke → recycle` 不产生对其风险的判别力，成本需目标机 + 集群 |

**待你确认**：上表三行确认后由本 skill（或你）写入 `test-plan.md` 的 `test-stances` 段（当前为占位，门禁视同未填）。确认记录将落本报告。

## 五、未覆盖项与原因

| 项 | 原因 |
|---|---|
| 未提交状态 | 本轮 97 文件改动仍在工作树；三件套草案的 diff 面取自 `git diff master`。准出前须先固化为提交（`aind-feature-qualify` 第一步） |
| `articles/testing-lead-test-layers.md:9` 的「题眼」 | 判定为普通中文用法（本文要点），非项目层机制残留；不改，理由见 change B 验收证据 §三 |
| 契约冻结串 21 处 | 小节名 / 列名 / 诊断串按 §11.2 与测试硬绑冻结，[禁止] 改名；见 change A 验收证据 §四 |
| `covers` 行号区间精确语法 | 本迭代无真实样本，留作 change C 的 Open Question；不阻断归档 |
| 迭代内 `test-reports/` 新证据 | 按边界不生成；由 `aind-feature-qualify` 产出分层证据 |
