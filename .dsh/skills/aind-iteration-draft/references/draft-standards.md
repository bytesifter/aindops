# 三件套起草标准（aind-iteration-draft 内部权威）

本文件是 `aind-iteration-draft` 的唯一行为标准：输入解析、三件套映射、不覆盖规则、人的确认点、报告落点。三件套结构本身由 `skills/_shared/templates/dev-notes/` 定义，本文件不复述。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、输入

| 输入 | 来源 | 说明 |
|---|---|---|
| 迭代页脚 | `dev-notes/feature/<迭代>/README.md` | 批次 / change 清单 / 内容面 / 分支 |
| change 工件 | `openspec/changes/<change>/proposal.md` `design.md` `tasks.md` | 本轮承载集 |
| diff | `git diff master...HEAD`（或显式范围） | 本轮改动面 |
| 既有三件套 | 迭代目录 `requirements.md` / `design.md` / `test-plan.md` | 存在则只做 diff，不覆盖 |

## 二、映射

| 目标 | 来源 | 规则 |
|---|---|---|
| `requirements.md` 需求清单 | change proposal 的 What Changes + tasks 分组 | 一条需求一个 `R-<n>`，全迭代唯一；只写「要什么」 |
| `requirements.md` 优先级 | proposal 的 Why / 风险 | 给依据，不写空等级 |
| `requirements.md` 判据摘要 | change tasks 的验收面 + test-plan | 每条至少一条可观察判据 |
| `design.md` 背景与约束 | change design 的 Context | 只写决策时必须知道的事实 |
| `design.md` 决策摘要 | change design 的 Decisions | 序号 / 决策 / 理由 / 备选否决 |
| `design.md` 关键取舍 | change design 的 Risks / 权衡 | 放弃什么、代价是什么 |
| `test-plan.md` 覆盖取舍 | tasks 验证项 + diff 面 | 按「验证成本 x 风险」写取舍 |
| `test-plan.md` 分层表态 | — | **留空**：只列三层槽位 + 建议理由，等人口确认 |
| `test-plan.md` 通过标准 | tasks 验证项 / checker | 可判定命令 / 计数 / 阈值 |

## 三、不覆盖

- 三件套任一已存在：读取现有内容 → 产出「建议增补 / 冲突」清单，[禁止] 覆盖写入；只允许在文件缺失时创建。
- 覆盖请求 [必须] 由人显式确认后才执行（确认记录落报告）。

## 四、人的唯一确认点

- **分层表态**（`test-stances` 的 unit / systest / e2e）：起草只给「建议 stance + 理由文本 + 待确认标记」，[禁止] 预填 `needed` / `not_needed` 与正式 reason。
- 人确认后，由本 skill（或人）把三行写入文件；报告记录确认人 / 时间。

## 五、报告落点

- **唯一落点**：`dev-notes/analysis/<YYYYMMDD>-iteration-draft-<feat_dir>/report.md`。与 `dispatch` 报告命名族同形（`<YYYYMMDD>-<动作>-<feat_dir>`）——迭代身份写进路径，不留给读者从上下文推断。
- **唯一性约束**：同日多迭代并行时，路径因含 `feat_dir` **天然互异**；[禁止] 以「目标路径当前是否已存在」作命名判据——并行分支互相不可见，两个分支各自都会判「不存在、无冲突」，冲突只在合并时以 add/add 显形（2026-11-27/28 实测）。
- **身份自证**：报告头部 [必须] 写迭代标识——`feat_dir` + `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/` 页脚指针（批次 / change 清单）；目录名只是投影，身份以内容为准。
- **存量冻结**：短名目录（`20261121` / `20261122` / `20261123` / `20261125` / `20261126` / `20261127`）与 master 已发布的 `20261127-iteration-draft` 为冻结产物，[禁止] 回改为新形态；本规则只**前向**生效。
- 内容：输入解析结果、草案清单、冲突 / 建议增补、待确认的三行、未覆盖项与原因。

## 六、边界

- 不跑测试、不写 `test-reports/`、不评分、不登记台账；
- 不改 change 工件、不改代码 / skills / norms；
- 不判门禁：`docs_triad` 与准出由 `aind-feature-qualify` 负责。

**最后更新**：2026-11-28
**版本**：0.2
