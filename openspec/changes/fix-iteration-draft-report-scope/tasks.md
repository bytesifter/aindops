# Tasks

## 1. 标准的报告落点与唯一性约束（规范面）

- [x] 1.1 `skills/and-iteration-draft/references/draft-standards.md` §五：把唯一落点改为 `dev-notes/analysis/<YYYYMMDD>-iteration-draft-<feat_dir>/report.md`，并写明与 dispatch 命名族（`<YYYYMMDD>-<动作>-<feat_dir>`）同形。验证：§五 含新路径且含「dispatch」对照句；旧短名形态不再作为唯一写法出现。
- [x] 1.2 同节增唯一性约束：同日多迭代并行时路径因 `feat_dir` 天然互异；**[禁止] 以「目标路径当前是否已存在」作命名判据**（并行分支互相不可见）。验证：§五 含该禁令原文。
- [x] 1.3 同节增身份自证义务：报告头部 [必须] 写迭代标识（`feat_dir` + `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/` 页脚指针）。验证：§五 含该义务句。
- [x] 1.4 同节增存量处置：短名目录（`20261121`/`20261122`/`20261123`/`20261125`/`20261126`/`20261127`）与 master 已发布的 `20261127-iteration-draft` 均为冻结产物，[禁止] 回改。验证：§五 含「冻结」与具体目录列举。
- [x] 1.5 刷新该文件页脚「最后更新 / 版本」（0.1 → 0.2，日期 2026-11-28）。

## 2. 消除第二写（skill 面）

- [x] 2.1 `skills/and-iteration-draft/SKILL.md` 义务段「冲突报告」：去掉内嵌具体路径，改为「落点 [必须] 运行时引用 `references/draft-standards.md` §五」，与该文件既有声明一致。验证：该义务行不再出现 `dev-notes/analysis/` 字面路径。
- [x] 2.2 该文件 frontmatter `version` 提升（行为正文变更）：`0.1.1` → `0.2.0`。验证：frontmatter 为 `0.2.0`（顺带把原 `.0.1.1` 的首点畸变形态一并复位为合法 `x.y.z`，F-123 族）。

## 3. 同步与守卫复核

- [x] 3.1 `python skills/_shared/local_copy_sync.py`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0；`python skills/_shared/tests/check_norms.py .` rc=0。验证：三条命令 rc=0（实测 sync 镜像 3 件、副本 0 处不一致、norms rc=0）。

## 4. 文档影响

- [x] 4.1 文档影响分析：本 change 只改 `skills/and-iteration-draft/` 两文件；`norms/core/AGENTS-docs.md` §1.8 **不改**（其 analysis 落点为 `<YYYYMMDD>-<主题>/`，主题自由段已容纳新形态，本 change 以指针引用而非复述）；`docs/` 面无报告路径引用。**不外溢文档任务**，豁免声明落本节。验证：`docs/` 内报告路径形态 0 命中；6 处 `iteration-draft` 命中均为 **skill 名**引用（`docs/charter.md`、`docs/reference/{loops,mode-matrix,norm-map,skill-map}.md`），与本 change 无关，无需改。

## Workflow follow-up

- 台账 F-165（P1 / 64）的关闭归 `and-feature-admit`（master 侧），依据 = 本 change 交付的落点规则 + 唯一性约束 + 存量冻结口径；关闭时证据列按本 change 路径与 2026-11-28 的 `AA` 实证更新。
- **迭代清单同步**：本 change 挂在迭代 `2026.11.27-session-domain-closeout` 下，其 `README.md` 页脚的 `**change 清单**` [必须] 由 3 条扩为 4 条（加入 `fix-iteration-draft-report-scope`），否则 `iteration_binding` 会判「孤儿 change」fail-closed。该动作在准出 / 准入阶段执行，不属本 tasks。
- **与当前合并冲突的关系**：本分支合并 master 时 `dev-notes/analysis/20261127-iteration-draft/report.md` 报 `AA`；按本 change 的规则，解法定为「保留 master 侧（已发布、冻结）+ 我方那份改名带 `-<feat_dir>`」。解冲突本身是准出链的写动作，不在本 tasks 内，但其结果应与本规则一致（留痕于准出报告）。
