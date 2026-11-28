# Design

## Context

现状（2026-11-28 实测）：

- `draft-standards.md` §五：报告落点唯一写法 `dev-notes/analysis/<YYYYMMDD>-iteration-draft/report.md`；该文件自述是「`and-iteration-draft` 的唯一行为标准：输入解析、三件套映射、不覆盖规则、人的确认点、报告落点」。
- `and-iteration-draft/SKILL.md:55` 内嵌同一路径表述（第二写），`:65` 又声明「报告落点 [必须] 运行时引用 draft-standards」——同一事实两处写，漂移风险。
- 规范层 `norms/core/AGENTS-docs.md` §1.8：`dev-notes/analysis/<YYYYMMDD>-<主题>/report.md`，主题自由段，无「必须唯一」以外的约束。
- 引擎 `worktree_merge_check.py` 只在 `TRIAD_REMEDY_HINT` 文案里提到 `/and-iteration-draft`，**不读该报告路径**——无门禁消费面。
- 实证：本次合并唯一冲突即该路径（`AA`），master 侧 `c02ce191` 已发布；2026-11-24 三个手工后缀目录为该形态的既存先例；`dispatch` 系列报告已用 `<YYYYMMDD>-dispatch-<feat_dir>` 且同日零碰撞。

约束：

- 报告是**分析留痕**（非迭代产物），落在 `dev-notes/analysis/`；迭代身份由 `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/` 页脚声明，分析报告不能依赖读者去别处查。
- 存量短名目录与 master 已发布文件属冻结产物，[禁止] 回改（仓内「冻结报告不回改」惯例，另见 F-06 处置口径）。
- 本仓 `openspec/` 不设 specs，本 change 走 `skip_specs: true`。

## Goals / Non-Goals

**Goals:**

- 让报告路径**由迭代身份决定**，因此在并行分支上必然互异，不依赖「当时仓库里有没有别人」。
- 把两条防复发规则写进唯一标准：唯一性约束（禁「冲突时才加后缀」）+ 身份自证（报告头写迭代名）。
- 消除 SKILL.md 与标准之间的第二写。

**Non-Goals:**

- 不改写存量 6 个短名目录，也不改 master 已发布的 `20261127-iteration-draft`。
- 不新增门禁 / checker（如「analysis 实例目录名必须含 feat_dir」的机械断言属另一主题；本次只落标准）。
- 不改 `norms/core/AGENTS-docs.md` 正文（规范层已允许自由主题；若后续要让「主题含迭代」成为通例，另立 change）。
- 不改 `dispatch` 报告命名（已是正确形态）。

## Decisions

### D1 采用「始终带迭代段」，不采用「冲突时才加后缀」

**选择**：`dev-notes/analysis/<YYYYMMDD>-iteration-draft-<feat_dir>/report.md`，无条件带迭代段。

**备选**：

- (a) 保持短名，遇冲突再加后缀 —— 否决：判据是「目标路径当前是否存在」，而并行分支**互相不可见**，两边各自都判「不存在」，冲突仍只在合并时出现。2026-11-27 的 `AA` 就是该判据失效的直接证据。
- (b) 两层目录（`<YYYYMMDD>-iteration-draft/<feat_dir>/report.md`）—— 否决：与 6 个短名存量目录的层级不一致（旧的是一层），且 dev-notes/README 的实例粒度按「一个动作一个目录」，两层等于把两个粒度混在一起。
- (c) 报告写进迭代目录（`dev-notes/feature/<迭代>/analysis/`）—— 否决：越出 §1.8 的层归属（迭代目录承载三件套与证据，分析产物归 analysis 层），且会与 `test-reports/` 的寻址面混淆。

**理由**：唯一性必须由**内容**（哪个迭代）决定，与本仓 dispatch 报告的既有写法同族；这是唯一在并行下仍成立的判据。

### D2 唯一性约束与判据禁令同时成文

**选择**：§五 增一条——同日多迭代并行时路径因 `feat_dir` 天然互异；**[禁止] 以「目标路径当前是否已存在」作命名判据**。

**理由**：只改路径字符串，下一批执行者仍可能按「短名顺手、撞了再说」行事；把错误的判据显式写死为禁止项，才能让规则可复核（复核者只需看路径是否含 `feat_dir`）。

### D3 报告自证身份（头部写迭代名）

**选择**：报告头部 [必须] 含迭代标识：`feat_dir` + 指向 `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/` 页脚（批次 / change 清单）。存量短名报告已普遍具备同等信息（既有实例头部就写了 branch / worktree / 迭代目录），故该义务不制造迁移负担。

**理由**：目录名是投影，身份是内容；两份报告并存时，读者与审计不该靠目录名推断归属。

### D4 消除第二写：SKILL.md 只留指针

**选择**：`SKILL.md` 义务段的路径不再内嵌具体形态，改为「落点 [必须] 运行时引用 `draft-standards.md` §五」，与该文件 `:65` 既有声明一致。

**备选**：两处都改同值 —— 否决：双写就是本次漂移的温床（同一文件内已出现「内嵌路径」与「必须引用标准」并存）。

### D5 只前向生效，存量冻结

**选择**：不改名任何历史目录；在 §五 写一句「存量短名目录为冻结产物，[禁止] 回改」，避免后人以「统一命名」为由批量改名（那会重写已发布的路径）。

## Risks / Trade-offs

- [目录名变长，习惯短名的人会写错] → §五 给唯一写法，且 D2 的判据禁令让错误可复核（缺 `feat_dir` 即不合规）；SKILL.md 只留指针，减少记忆面。
- [存量短名与新长名并存，看起来不一致] → 已知并接受：短名为冻结产物，长名为新规则；D3 的身份自证使两种形态都可读。
- [下游项目继承了该 skill 后仍用旧形态] → 本 change 随 `and update` 分发；下游历史目录同样按「冻结不回改」处理，新起草走新规则。
- [有人把本规则外推到 dispatch 之外的 analysis 产物] → §五 只约束本 skill 的报告；其他 analysis 产物（审计 / 分析）仍按其所属标准，不在本 change 扩面。

## Migration Plan

- 无数据迁移；两条文件文本变更随合并生效。
- 存量：6 个短名目录与 master 的 `20261127-iteration-draft` 均不动。
- 回滚：`git revert` 合并提交即可。
- 验收：`check_skill_copy_sync.py` rc=0（`.dsh` 副本同步）、`check_norms.py .` rc=0；`draft-standards.md` §五 含新形态 + 判据禁令 + 身份义务三条；`SKILL.md` 义务段不再出现具体路径。

## Open Questions

（无——命名形态、判据禁令、身份义务、存量处置与同步面均已在 D1–D5 定档。）
