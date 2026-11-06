# Design

## Context

见 `proposal.md`「Why」。设计相关的当前状态（均已核实）：

- `norms/AGENTS-deploy.md` 内以「base」表「基础镜像」义的位置共 5 行 7 处：§三:90「构建 base + 运行期镜像」、§三:141「构建 base + 运行期」与「`FROM` 引用的 base 镜像」、§十:267「构建期 base 拉取」、§十:273「应用半（应用镜像 / base 镜像 / 部署清单）」、§十:278「`FROM` 的 base」。
- 同文件已用中文写法的位置：§二.2:59「基础镜像预热」、§八:223「应用制品（基础镜像 / 应用镜像）」、§三:91「registry 内的构建基础镜像属应用制品」。
- `skills/` 侧一致性更高：`and-env-tidy`（构建基础镜像缓存）、`and-feature-qualify` / `and-feature-admit`（基础镜像预热）、`and-machine-manage`（构建基础镜像）、`_shared/references/safety-redlines.md`；`deploy/README.md` 不出现该词。**活跃面没有一处用 `base 镜像` 作为规范写法。**
- 旧名台账 `norms/retired-names.yaml` 已承载三类旧名：skill 名（`and-machine` → `and-machine-manage`）、标题级（`OpenSpec Skill 协作契约` → `OpenSpec 变更工作台规范`）、文件名级（`AGENTS-language.md` → `AGENTS-writing.md`）——词级旧名入账与其既有扩面口径同向。
- 台账的匹配与扫描口径（`check_skill_contracts.py` §I2）：正则为 `(?<![a-z0-9-])<old>(?![a-z0-9-])`；扫描面 `AGENTS.md` / `README.md` / `cli/README.md` / `norms/**/*.{md,yaml}` / `docs/**/*.md` / `skills/**/*.{md,py,sh}`；跳过 `.opencode/`、`openspec/changes/`、`dev-notes/`、`articles/`、`node_modules/` 等。
- 无代码断言依赖该写法：`skills/**/*.{py,sh}` 与 `deploy/` 内零命中。

## Goals / Non-Goals

**Goals:**

- 活跃面零个「base 镜像」写法，且 `norms/` 内同一概念只有「基础镜像」一个名字。
- 词面统一后术语索引与正文可互相检索（索引词条名 = 正文用词）。
- 用机械手段防回潮（台账），而不是靠审计记忆。

**Non-Goals:**

- 不碰归属、清理口径、就绪判据、`carrier` 语义（见 proposal 非目标）。
- 不改 `FROM` 指令、`base` 作为 Dockerfile 关键字的语境；不改 `base clone` 这类 git 语汇（不同概念）。
- 不改 `skills/` 侧文件（已是目标写法），也不改 `_shared/references/base-definition.md` 这个文件名（`base` 在此指「裁决基础」，与镜像无关）。

## Decisions

### D1 统一方向取「基础镜像」（中文），不取「base 镜像」

- 理由三条：① 活跃面多数已是中文写法，改动面最小（5 行 vs 涉及 skills 5 文件）；② 「base image」有标准中文对等词，不属于语言政策下「技术术语保留英文」的对象，英文只在 Dockerfile 关键字语境成立；③ 术语索引词条名与正文用词一致后可按词检索。
- 备选（否）：反向统一到 `base 镜像` —— 要改 `skills/` 5 个文件 + `norms/` 2 处，改动面更大，且把中文规范正文的常用词换成英文，与多数写法逆向。
- 备选（否）：两种都留、只在 glossary 记别名 —— 不解决维度 ④「同一概念不多名」的判定，门禁照旧卡住。

### D2 逐处替换，保留「base」的合法语境

| 行 | 现状 | 改为 |
|---|---|---|
| §三:90 | 镜像清单全集（构建 base + 运行期镜像） | 镜像清单全集（构建基础镜像 + 运行期镜像） |
| §三:141 | 镜像清单全集（构建 base + 运行期，…） | 镜像清单全集（构建基础镜像 + 运行期，…） |
| §三:141 | `FROM` 引用的 base 镜像 | `FROM` 引用的基础镜像 |
| §十:267 | 运行期 pod 拉取 + 构建期 base 拉取 | 运行期 pod 拉取 + 构建期基础镜像拉取 |
| §十:273 | 应用半（应用镜像 / base 镜像 / 部署清单） | 应用半（应用镜像 / 基础镜像 / 部署清单） |
| §十:278 | 构建期 `FROM` 的 base | 构建期 `FROM` 的基础镜像 |

- 理由：只换名词，句子结构与断句不动，语义零漂移；`FROM` 仍为代码语汇原样保留。
- 备选（否）：顺带把「镜像清单全集（构建基础镜像 + 运行期镜像）」改写成「构建期镜像 + 运行期镜像」——会引入第三种叫法，与 D1 目标相反。

### D3 台账登记「base 镜像 → 基础镜像」

- 理由：这是本仓第一条例「词级」旧名，但台账已承载标题级与文件名级旧名，扩到词级不新增机制；入库后 `check_skill_contracts.py` 的 I2 会在活跃面（`norms/` `docs/` `skills/` 等）拦住回潮，正是维度 ④ 一直靠人记的那件事。
- 匹配细节：旧名串取 `base 镜像`（含空格与「镜像」二字），正则边界 `(?<![a-z0-9-])…(?![a-z0-9-])` 只命中该整词，不误伤 `base` 单字、`base-definition.md`、`base clone`、`FROM base`。
- 备选（否）：不入账，只改文 —— 下次有人写回英文写法时无人拦，本次的问题会重现。
- 风险与处置：若入库后出现无法解释的命中（如某文件把旧写法作为反例保留），按台账既有机制加 `allow` 条目并附 `reason`，**不要**为迁就而放宽正则；若命中面大到来不及逐条处置，则撤回该条并只保留正文替换（把结论记入 tasks 的验证备注）。

### D4 glossary 只改词条名，不动词条正文与指针

词条名「应用 base 镜像」→「应用基础镜像」；一句话辨识与 `./norms/AGENTS-deploy.md` §十 指针保持不变。

- 理由：`align-runner-image-ownership` 的 D5 已定「glossary 指针式、不复述定义」，本次只对齐词面，不新增正文；指针目标 §十 的内容不因 D2 的替换而改变指向。
- 备选（否）：词条名保留英文并加「（基础镜像）」别名 —— 索引里出现一个正文已不用的词面，检索时会把人导向不存在的写法。

### D5 改动顺序与元数据

1. 先 `AGENTS-deploy.md` 五处正文替换，并同批升尾部元数据 4.2 → 4.3（`最后更新` 取改动当日）。
2. 再 `AGENTS-glossary.md` 词条名替换 + 元数据 0.10 → 0.11。
3. 最后登记台账条目（放最后，是为了让 I2 的首跑基线就是「已改完的正文」，出现命中必然是真问题）。

- 理由：台账条目一旦先入，中途每跑一次检查器都会命中尚未改完的行，噪声掩盖真实命中。

## Risks / Trade-offs

- [台账条目把 `base 镜像` 当旧名，可能命中未被预料的位置（`docs/`、`cli/README.md`）] → 已实测：活跃面零命中（`docs/`、`cli/README.md`、`skills/**` 均无）；tasks 里把「入库后 I2 零命中」写成硬验证项。
- [词面统一后，读者以为 `FROM` 的 `base` 也被改名] → D2 明确保留关键字语境；§十 的替换只改「指代镜像对象」的名词，`FROM` 原样。
- [与 `align-runner-image-ownership` 的 §十:273 重叠] → 顺序固定为「③ 先落地、④ 在其文本上叠加」；若两条 change 改动同一行产生冲突，以 ④ 的替换为准（③ 的语义内容不变）。
- [审计 ④ 从「待确认」翻为「通过」需要重跑 `and-norm-audit`] → tasks 里把重跑与回勾 ③ 的 3.2 写成显式步骤，不靠推断。
- [元数据版本升级被判无实质变更] → 两篇规范正文均有实际替换，且 `check_norms.py` 的 `norm-metadata` 依赖版本 + 日期，必须同步。

## Migration Plan

1. 正文替换（`AGENTS-deploy.md` 5 行）→ 跑 `check_norms.py`。
2. 索引词条名替换（`AGENTS-glossary.md` 1 行）→ 跑 `check_norms.py`。
3. 台账登记 → 跑 `check_skill_contracts.py`（期望 0 命中）与 `check_norms.py`（期望 errors=0）。
4. 重跑 `and-norm-audit` 的维度 ④，回勾 `align-runner-image-ownership` 的 task 3.2。
5. 回滚：本变更只改 3 个 Markdown / YAML 文件，`git revert` 即可；无数据、无部署、无集群状态参与。

## Open Questions

- 第二个词级旧名（如「应用制品」未来改名）出现时，台账是否需要按词级条目单独分组注释——本次沿用现有「注释分组」写法（标题级 / 文件名级之后加词级），不新增结构。
- `deploy/README.md` 与 `docs/` 未来若引入「基础镜像」的新表述，是否需要在术语索引补别名——待实际出现再评估，不影响本次结论。
