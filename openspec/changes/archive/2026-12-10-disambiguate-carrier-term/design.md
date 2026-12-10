# Design

## Context

动机见 `proposal.md` —— Why。这里只记约束与现状态。

- **冻结面**：声明面键 `test_units.carrier` 已被裁决冻结（2026-12-09 用户口径「不允许跨项目」）——本仓 `deploy/project.yaml` 两个被测单位实写 `carrier: shared-runner`，下游项目各有副本，改名即 breaking。
- **快照约束**：`norms/core/` 与 `skills/_shared/references/` 是双向对拍关系（`check_core_snapshot.py` 校验、`sync_core_snapshot.py` 生成，明文 [禁止] 手改快照）。本 change 涉及 `evidence-contract.md` / `gate-rubric.md` / `verification-pipeline.md` 三份核心层文件。
- **装配副本约束**：`.dsh/skills/` 是宿主装配副本，由 `skills/_shared/local_copy_sync.py` 同步；`check_skill_copy_sync.py` 守卫一致性，不一致即「运行期读的是旧契约」。
- **机器读面纪律**：`AGENTS-writing.md` §11.2 规定机器读面 [禁止] 为「人读便利」改键名。本 change 改 `carrier_state` / `carriers` 属**消歧**而非便利，[必须] 在 design 显式记因，并保证键名与消费面同一次提交内改齐。
- **跨批次约束**：批次 ⑤（`checker-consistency`）的 F-112 / F-106 与本 change 同改 `norms/core/AGENTS-skill.md`（不同节）。

## Goals / Non-Goals

**Goals：**

- `carrier` 在散文、代码标识符、机器读面键名三处收敛为**单一义**（测试执行载体），使其与冻结的声明面键一一对应。
- 中文「执行载体」的双义对撞消除：脚本义让位，测试义独占。
- 术语收敛有可复核的机械判据（grep 断言），不靠人工记忆。

**Non-Goals：**

- 不改 `test_units` 的 schema 形状、不改 `carrier` 取值闭集（`local` / `in-image` / `shared-runner`）。
- 不改 `summary.json` 的 `carrier` 字段语义与门禁对账逻辑。
- 不改内部函数名（`parse_carrier` / `_classify_carrier` / `_carrier_segment` / `carrier_problems`）——见 D3。
- 不新增检查器来判散文限定（见 D7）。
- 不动 `build` 的脚本名与入口动词名（见 D8）。

## Decisions

**D1 `carrier` 义收敛方向：键冻结，`carrier` 独占测试执行载体一义。**

用户裁决「不允许跨项目」→ 键不能改 → `carrier` 被锚死在测试义（声明面 schema 键 + `summary.json` 字段 + 门禁对账都用它）。既然该义无法让位，其余四义 [必须] 让位。这是「一次裁决决定四个改名的合理性」——不是四次独立取舍。

Alternative（改键 `test_carrier` + 迁移窗口）否决：跨项目 breaking，与用户裁决直接冲突。Alternative（双键过渡）否决：违反 `declaration-contract.md:33`「每个键只在一个声明面维护」的立法精神，且过渡期两键并存正是新的撞词源。

**D2 承载形态：中文保留、英文脱钩。**

该义的中文正典本就是「承载形态」（`docs/architecture/system-model.md:48`/`:56` 已在用），而英文借用了 `carrier`（`:122`）。裁决只需**收回英文借用**，不需要造新词。`AGENTS-skill.md:84` 现为「载体（carrier）」括号注形态，改为中文前置「承载形态」，与 `AGENTS-writing.md` §六.1「重要概念首次出现附英文」的精神一致但不再附 `carrier`（该英文已归测试义）。

Alternative（把承载形态英文改为 `surface`）否决：`surface` 在本仓已用于「面」（机器读面 / 人读面 / 观测面 / 行为面），引入 `surface` 会制造**新的**同词多义——与本次收敛目标反向。

**D3 承接态：对外键名改 `assignment_state`，内部函数名保留。**

四态描述「承接对象（worktree / 分支 / 会话）是否还在」，与台账「承接」段同源，故中文定「承接态」、英文取 `assignment_state`。改的闭集 = **对外可见面**：`dispatch-plan` JSON 的 `carrier_state` 键、`dispatch` / `register` 两个 SKILL.md 与 `ledger-standards.md` 的键名引用、单测断言。内部函数名（`parse_carrier` / `_classify_carrier` / `_carrier_segment` / `carrier_problems`）保留——读者看不到它们，改名只会把 diff 膨胀到 40 处以上、淹没真正的对外契约变更，评审成本与收益不成比例。

Alternative（内部函数名一并改）否决（同上）。Alternative（键名也保留，只改文档用语）否决：违背乙 的全收口径，且代码里继续留 `carrier` 字样会让下一个读者重新困惑。

**D4 行为面与迭代载体：借「面」与「对象」两个既有词族。**

`BEHAVIOR_CARRIER_SUFFIX` 指 program 面内承载行为的 markdown → 中文「行为面」、英文 `behavior_surface`。选「面」是因为本体系已有「机器读面 / 交接面 / 人读面 / 观测面」的成熟词族，行为面正好同族；归类输出键 `carriers` 同步改 `behavior_surfaces`。

`loop_ops_metrics.py` 的 `carriers` 指在途迭代快照统计 → 与 D6 的「迭代载体」合并为同一中文词，英文键 `iterations`。

Alternative（保留「载体」只加限定「行为载体 / 迭代载体」）否决：这两处是**机器读面键名**，散文加限定解决不了键名撞词；且乙 的口径是「`carrier` 字样全部退出非测试义」。

**D5 执行载体（脚本义）→「引擎」。**

6 个 skill 的固定小节写「**执行载体**：`scripts/machine.sh`」，与测试义完全同名，是本批**最尖锐**的对撞（同一个四字词在两类文档里指两件事）。让位的必须是脚本义（测试义绑定冻结键）。

选「引擎」：本仓「引擎」已是单义词族（`ledger` 引擎、机器域共用引擎、merge check 引擎 = 承载实现的共享脚本 / 模块），语义自洽。

Alternative「实现落点」否决：生造词、无既有用法。Alternative「执行脚本」否决：丢了「共用 / 承载实现」这层含义。Alternative「执行入口」否决：**「入口」在本体系已是专名**（`deploy/deploy.sh` 动词、能力的另一种载体），替换会引入新的同名词对撞——正是本次要消灭的病。

**D6 「载体」全面收敛：术语面逐义定名，契约冻结面例外（实施期修正）。**

原 D6 写「裸『载体』33 处，全在 feature / 废弃 / 看管语境，所指都是迭代级对象」——该数字来自一次 `**` 通配未递归到底的 grep，**前提不成立**。实施期实测：`norms/` 72 行、`skills/` 80 行含「载体」，分属十余个概念，其中大量是普通语言用法或**契约冻结面**。

修正后的口径（人裁决 2026-12-09：「全面」）——**术语面 100% 覆盖，普通语言与冻结面不动**：

| 现用法 | 定名 | 依据 |
|---|---|---|
| 已合并 / 未合并 / 在途载体、载体回收 | **迭代载体** | 迭代级对象（worktree + 分支 + 会话） |
| 行为载体 | **行为面** | 与 `behavior_surface` 对齐 |
| `载体感知活跃` | **在途活跃感知** | `inventory` 可选键语义 |
| `载体形态三分` / `载体A·B·C` / `载体形态` | **在途形态三分** / **现场承载A·分支承载B·登记承载C** / **在途形态** | 看板形态判据 |
| `git 载体` / 代码载体 | **git 对象** / **代码对象** | 非迭代对象 |
| 数据载体本体 | **数据本体** | PVC / 宿主数据目录 |
| 测试载体（等待类） | **测试执行载体** | 归义 [2] |
| 跨载体 / 所有载体共用 | **跨对象类** / **所有对象类** | 回收契约的对象分类 |
| 载体状态码 / 载体被进程占用 / 换载体绕过 | **对象状态码** / **目录被进程占用** / **换通道绕过** | 通道与状态语义 |
| 同一载体（配置） | **同一机器** | `HOST` / `REGISTRY` 同机 |
| 宿主自己的载体 | **宿主自有通道** | 宿主 API 通道 |
| 典型载体 / 账本载体 / 文档载体 | **典型落点** / **账本** / **文档落点** | 普通语言收束 |

**契约冻结例外（[禁止] 改名，本 change 保留原样）**——依据 `AGENTS-writing.md` §11.2「交接面小节名与列名 [禁止] 改名」与测试硬绑：

| 冻结串 | 约束来源 |
|---|---|
| `## 已合并载体残留（无主）` | `test_governance_report_template.py:21` `ANCHOR_BEFORE` 硬绑；`reclaim-contract.md` 乙档判据引用 |
| 看板列名 `载体 / 进度` | §11.2 列名冻结（`audit-standards.md` §5） |
| `承接失效（载体已回收）→ 可重派` | `ledger.py` `STALE_CANDIDATE_REASON`，`test_dispatch_parallel.py:159` 等处断言 |
| 声明面键 `carrier` | A1 已裁决冻结 |

Alternative（把小节名一并改）否决：守卫硬绑 + §11.2 明禁，改则碰红。Alternative（只改 21 处迭代级、其余不动）即原 D6 口径，被人裁决否（选「全面」）。

**D7 同名词消歧纪律落 `AGENTS-glossary.md`，不配检查器。**

该文件定位是「体系名词的**唯一索引**」，管「一词多义」本就是索引职责；且它明文「不复述定义正文」——消歧纪律是**索引职责**而非定义，落在那里不越界。

Alternative（落 `AGENTS-writing.md` §十「词汇与语气纪律」）否决：该节主题是**文风与修辞**（黑名单、判据一刀、不猎杀修辞），术语消歧塞进去破坏主题单一权威（`AGENTS.md` §六.7）。

**不配检查器**：散文里「carrier 是否带了承载对象限定」无法可靠机械判，硬上 checker 只会产生假红与逐轮人工豁免（先例教训 F-146 计数断言硬编码即此类）。纪律靠评审 + 机械判据（D9）兜住可判部分。

**D8 `build` 两义加限定、不改脚本名。**

入口动词 `build`（镜像构建）是流水线步骤身份（`verification-pipeline.md` 五步之一），名字不能动；`npm run build`（`tsc`）是 npm 生态惯例，也不能动。故只能加限定：散文里分别写「镜像构建」与「程序构建」，并在 `verification-pipeline.md` 步骤表说明「本步指镜像构建，不同于程序构建」。

Alternative（给程序编译正名 `compile`）否决：脚本名改不了，正名只会在「`build` 脚本干的是 compile」之间制造新错位。

**D9 验收判据：机械断言 + 人工抽样两层。**

机械层（每条一个可跑断言）：

| 编号 | 断言 | 白名单 |
|---|---|---|
| A9-1 | `skills/**/SKILL.md` 中 `**执行载体**：` 形态 0 命中 | 无 |
| A9-2 | `BEHAVIOR_CARRIER_SUFFIX` / `carrier_state` 字样 0 命中 | 内部函数名（`parse_carrier` / `_classify_carrier` / `_carrier_segment` / `carrier_problems`） |
| A9-3 | 「执行载体」非测试义 0 命中 | `AGENTS-test.md` / `AGENTS-deploy.md` §10.1 / `evidence-contract.md` / `gate-rubric.md` / `verification-pipeline.md` / `AGENTS-test-flow.md` / glossary 两条 |
| A9-4 | `check_core_snapshot.py` 绿 | 改 `norms/core/` 后已跑 `sync_core_snapshot.py` |
| A9-5 | `check_skill_copy_sync.py` 绿 | 已跑 `local_copy_sync.py` |
| A9-6 | 声明面无漂移：`skills/and-*` 目录数不变、`mode-matrix.md` 计数声明不改 | 本 change 不动 skill 集合 |

人工层：抽样 ≥10 处复核替换后语义未失真（写进证据，覆盖 #1 / #6 / #8 三类改动）。

Alternative（只做人工复核）否决：不可复核、跨轮不可回归。Alternative（加 checker 断言散文限定）否决：同 D7。

**D10 与批次 ⑤ 的同文件冲突：④ 先合、⑤ 后合。**

本 change 只改 `norms/core/AGENTS-skill.md:84` 一行（承载形态定性句），批次 ⑤ 的 F-112 改 `:31`/`:53`（版本格式口径）、F-106 改 `:22`（示例动作段）。同文件不同节，git 可自动合。约定 **④ 先合、⑤ 后合**：④ 只动一行散文，⑤ 动口径与示例、体量更大，让后者 rebase 成本更低。

Alternative（挪到同一批）否决：两批主题不同（术语收敛 vs 检查器一致性），合并批次会让 change 边界模糊。

## Risks / Trade-offs

- [机器读面键改名破坏下游 skill 消费] → 键名与消费面（2 处 SKILL.md / 标准引用 / 单测）**同一次提交内改齐**，靠 `dispatch-plan` 冒烟与单测兜住。依据 §11.2 的例外理由已在 D3 记因。
- [33 处机械替换造成语义失真] → D9 人工层抽样 ≥10 处复核；有疑处按对象单独改。
- [核心层快照漂移] → 改 `norms/core/` 后立即跑 `sync_core_snapshot.py`，A9-4 兜住。
- [装配副本漂移] → 改 `skills/` 后立即跑 `local_copy_sync.py`，A9-5 兜住。
- [与批次 ⑤ 合并冲突] → D10 顺序约定；冲突面仅 `AGENTS-skill.md` 一处一行。
- [术语收敛被后续轮次回退] → D7 的纪律 + 词表辨识行提供长效锚；机械判据 A9-1 至 A9-3 可逐轮复跑。

## Migration Plan

1. **改前勘察**：读 `check_skill_copy_sync.py` / `check_core_snapshot.py` / 三个台账 checker 的断言面，产出「会踩的断言清单」——避免改到一半才发现守卫另有断言。
2. **核心层 → 快照 → 装配副本**的顺序落：`norms/core/` 改完即跑 `sync_core_snapshot.py`；`skills/` 改完即跑 `local_copy_sync.py`。两步各以 checker 绿为界。
3. **引擎与守卫改动独立可回退**：`ledger.py` / `worktree_merge_check.py` / `loop_ops_metrics.py` 的键名改动均为纯重命名，回退 = git 还原。
4. **回滚策略**：全部为文本与标识符改动，无数据迁移、无运行时状态变更；回滚 = 还原提交。
5. **跨批协调**：本 change 先合 master，批次 ⑤ 后 rebase（D10）。

## Open Questions

无——五义收敛方向、替换词、验收判据均已裁决（2026-12-09 会话）。
