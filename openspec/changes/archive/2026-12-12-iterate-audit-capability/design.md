# Design：iterate-audit-capability

## Context

两轮审计实证与探索裁决见 proposal.md。约束：判定标准入 `norms/core/AGENTS-audit.md`（Q1 归属：跨项目通用）；体系哲学 = 声明制 + 单一权威 + checker 可判定 + 唯一投影纪律（`AGENTS-skill.md` §二 禁第二份清单）；活跃面规模已知（norms / docs / skills / cli / deploy + 根件，C1 同量级秒级可扫）；审计只发现不修（`AGENTS-audit.md` §五）。

## Goals / Non-Goals

**Goals:**

- 树结构缺陷判定词族 + 「无父必声明」判据入规范（唯一判定权威）
- 一个树视图引擎使 C4 / C5 / C11 / BC1 四格可跑（未检查面 6 格 → 1 格：C3 / C9 仍 blocked）
- 沉淀退役机制首批实装（N1 / N2 / N6 / N7 机械面标记）
- 候选池阈值落取值面，不写死进规范

**Non-Goals:**

- 不做偏离的自动扫描（依赖跨轮树快照 diff 基线，本轮只交付快照产物形态，扫描 = V2，见 D8）
- 不做 C7 白名单内容裁决（引擎出候选，人裁独立）
- 不动 check_norms（checker 自指检测归 F-210 线）
- 不动 C6 口径（独立小 change）、C9（blocked_by=F-206）

## Decisions

### D1 树视图 = 派生视图，不建声明物索引

审计运行时从既有权威面动态构建，HEAD 一致快照。**否决**「声明面树索引」：索引是成员/边的第二份清单，正面违反唯一投影纪律（`AGENTS-skill.md:104` 禁第二份清单的前车）；且索引自身成为新的失真源与被审计对象（自指循环）。代价：每轮审计重算（活跃面秒级，可接受）。C5 的判据是「多源**同值**」——互检（N 源两两一致即通过），不需要基准索引。

### D2 六种边形态统一识别（树视图的输入面）

| 边形态 | 来源 | 消费格 |
|---|---|---|
| markdown 链接 + §锚 | 全活跃面 | 孤立（入度）/ 断层（锚缺失） |
| 上游引用条款（「上游架构文档章节」句式） | docs/technical | 断层 / 偏离候选 |
| 变更-文档映射表行 | `norms/flow/AGENTS-docs-flow.md` §二 | 断层（映射行→docs 缺） |
| 迭代页脚 change 清单 | dev-notes/feature/*/README.md | 叶在位（BC1） |
| config context 目录声明 | `openspec/config.yaml` | 实现树 ↔ 声明 diff |
| 成员投影（路由表 / mode-matrix / skill-map / layout 段 / norm-map） | 各单一权威面 | 多源互检（C5/C11） |

### D3 四缺陷判定算法与占位声明闭集

- **孤立** = 活跃面节点入度为零 **且** 无占位声明。占位声明识别闭集（首版）：① `docs/charter.md` §七「（未建）」式占位桩；② 规范正文显式「未实现 / 占位 / 未建」条款；③ `norms/core/retired-names.yaml`（已退役即有归属）。
- **重叠** = 同域候选对（共享父节点 ∪ shingle 相似度 ≥ 阈值）→ AI 语义判定（引 `AGENTS-docs.md` §1.3 同主题切分条款），引擎不出结论只出候选对池。
- **断层** = 父声明存在而子缺失，按 D2 边类型分派（映射行指向的 docs 缺 / context 声明目录缺 / 上游引用锚缺——锚缺失与 link checker 有部分重叠，取「全链」视角去重：link checker 报死链，断层格报「链上缺节点」）。
- **偏离** = 父改子未跟的存量复检，**V2**：本轮树视图 JSON 落报告附录形成基线，下轮 diff 出偏离候选。

### D4 引擎落位 = `skills/aind-project-audit/scripts/`，不进 `_shared/tests/`

树视图全量扫描成本与 per-commit 节奏不匹配；C1/C6 先例 = 审计时跑的机械格引擎。同型复用（`--root` + `--json` + fixture 单测）。

### D5 多源互检源闭集（C5/C11 首版）

路由表 §二 ↔ norms/ 目录实存 ↔ `docs/reference/norm-map.md` 主题清单 ↔ `skills/aind-*` 目录 ↔ `mode-matrix.md`/`skill-map.md` 计数。互检通过 = 两两同值；任一源缺失按「该源不存在」降级记因，不误报。

### D6 扫描范围与排除面

活跃面 = `norms/` + `docs/` + `skills/` + `cli/` + `deploy/` + 根件（AGENTS.md / README.md）。排除：`dev-notes/`（迭代层，B 对象归台账/治理线）、`openspec/`（工作台）、`articles/`（文章域归 `aind-article-validate`，`AGENTS-audit.md` §1.2 域外排除）、`.dsh/` 镜像（generated-file）。取值落 `agents-defaults.yaml` `audit.tree_view:` 段。

### D7 N3 扩域裁决 + 沉淀标记语法

- **N3 扩域**：断言从「norms 同题唯一权威」改写为「全树同题唯一（规则正文 + 产物文档，语义判据锚 §1.3）」——判据同源不拆格（§3.1 唯一归属），候选对池供其消费。
- **沉淀标记语法**：矩阵状态字段支持 `已沉淀（机械面→<引擎名>；语义面保留）`；N2 即此形态（死链/锚检查已由 check_norms 承接，自然语言自指语义面保留）。报告对账「已沉淀」态取该标记。

## Risks / Trade-offs

- [候选池膨胀 → 语义判定成本失控] → 阈值可调（取值面）+ 首版仅同层同面比对 + 报告强制报候选池大小
- [边形态识别漏 → 孤立误报] → 判定纪律：候选非结论，报告分「确定性（入度）」与「语义判定」两列；fixture 单测覆盖六形态各一正例一反例
- [norm-map 与规范修订漂移] → `check_norm_map` 把关 + tasks 显式同步任务
- [占位闭集漏项 → 孤立误报] → 闭集首版从窄，漏项经审计报告「待人工确认区」反馈迭代
- [沉淀标记被误读为整格退役] → 标记语法自带「语义面保留」注记，复跑义务只豁免机械半边

## Migration Plan

规范修订同轮完成：norm-map 主题行核对 + `.dsh/` 镜像同步 + 守卫全绿（`check_norms` / `check_norm_map` / `check_bom_free` / `check_skill_copy_sync` / `check_trigger_load`）。回滚 = 单 change revert（规范与引擎同 change 同回滚单元）。下一轮 `aind-project-audit` 按复审规则跑：N1/N2/N6/N7 沉淀验证 + C4/C5/C11/BC1 首跑（关闭行所属格子必跑）。

## Open Questions

- C7 白名单内容（跨面合法形态清单）：待引擎首轮候选产出后由人裁决，不在本 change。
- 偏离扫描的基线间隔（每轮 diff vs 按触发）：V2 立项时定。
