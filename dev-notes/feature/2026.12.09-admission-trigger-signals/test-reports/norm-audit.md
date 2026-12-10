# 规范体系审计报告（admission-trigger-signals）

> 时间：2026-12-10T09:27:12+08:00（Asia/Shanghai）
> entry_fingerprint：worktree `D:\code\andops\.agents\worktrees\admission-trigger-signals` / 分支 `feature/admission-trigger-signals` / session: N/A（子代理会话，宿主未暴露）
> 审计对象：worktree HEAD `9046bf89`（分支 `feature/admission-trigger-signals`；merge-base master = `cb527d79`）的规范体系——根 `AGENTS.md`、`norms/` 下除 README 外的规范 / 契约 / 标准文件、`norms/agents-defaults.yaml`、`norms/core/retired-names.yaml`、`docs/reference/norm-map.md`；根 §六 声明的检查器同时扫描 `skills/` 侧。
> 范围：八维度全树审计 + 本轮改动（`cb527d79..HEAD`）命中面六文件专项复核。只读：除本报告外未写任何文件，未执行任何 git 写动作。

## 确定性检查记录

- 主检查器：`D:\code\andops\.agents\worktrees\admission-trigger-signals\skills\_shared\tests\check_norms.py`（根 `AGENTS.md` §六「规范一致性检查器」声明；按绝对路径运行，参数为本 worktree 根）。**rc=0**；JSON `summary`：`errors=0` / `warnings=11`；`findings` 11 条，全部 `rule=norm-ref-direction`（dim ⑪，advisory，供 AI 复核；见待确认 P2）。
- 第二检查器：`skills/_shared/tests/check_skill_contracts.py`（同一 §六 声明；脚本无位置参数，cwd = worktree 根运行）。**rc=1**；命中 2 处旧名（`roadmap` → `charter`）：`norms/core/AGENTS-glossary.md:63`、`skills/aind-workitem-register/references/ledger-standards.md:51`。脚本为文本输出，无 JSON summary。
- 补充对拍：`skills/_shared/tests/check_norm_map.py` **rc=0**，输出「[norm-map] OK（成员 49 件；地图 49 行）」。
- 说明：check_norms 的 11 条为 warning（exit=0），非 error；按 `aind-norm-audit` SKILL.md「存在发现项即确定性问题」的字面口径，这 11 条已单列为待人工确认，不以 AI 判定替代脚本。

## 一行结论

- **不通过**：确定性 0 error / 11 advisory warning，且第二个声明检查器 2 处旧名命中；八维度 3 通过（⑥⑦⑧）/ 2 不通过（③④）/ 3 待确认（①②⑤）；确证 4 条（本轮新增 2：C1/C2；存量 2：C3/C4）、待人工确认 7 条、信息·通用项 5 条；本轮改动引入 2 条确证问题，内容面不满足准入条件。

## 八维度判定板

| 维度 | 确定性 | 语义 finding | 判定态 |
|------|--------|-------------|--------|
| ① 归属与加载 | layer-membership 0 error（§二 声明与目录双向一致） | P1：`triggers:` 段触发条件归属与 §六.1 存在张力；新文件层 / 加载声明与 §2.2 一致 | 待确认 |
| ② 交叉引用 | ref-exists 0 / anchor-resolves 0 error；11 warning（⑪ 方向清单） | P2：11 条跨层承载引用待复核；P5：轻量通道命令路径基准；P6：路径基准不统一（含 2 处任何归一方式下均不可达） | 待确认 |
| ③ 边界与重复 | 无脚本项 | C1：轻量通道取值在规范正文与取值面重复（本轮新增）；P3：新细则文件重复根 §六 判据句；P7：纯文档白名单规范与门禁口径不一 | 不通过 |
| ④ 内部一致性 | chapter-number 0 error；旧名 2 命中（check_skill_contracts rc=1） | C2：workbench §一 :12 与 :13 互斥（本轮新增）；C3：旧名台账 YAML 重复键致映射损坏；C4：退役名 2 处活跃面命中；I5：§六.3 压缩后未留加粗豁免说明 | 不通过 |
| ⑤ 可执行性 / 正确性 | platform-hint 0（advisory） | P4：负向面 / 轻量通道落盘路径未闭合；I2：守卫未消费 `admission.lightweight.trailer` | 待确认 |
| ⑥ 元数据 | metadata / type 0 error | 无（依据：根 `AGENTS.md` §六.2；脚本 0 error） | 通过 |
| ⑦ 语言政策 | bold-modal / SHALL-MUST / en-emphasis 0 error | 无合规问题（依据：根 `AGENTS.md` §六.3 + `AGENTS-writing.md` §四；脚本 0 error）；I1 为建议项（英文记法） | 通过 |
| ⑧ 时效性 | 无脚本项；外部事实在线核实 1 项 | 无过时命令（依据：⑧ 时效性通用项口径，已在线核实 1 项外部事实）；I4 为表述更新建议 | 通过 |

## 确证问题区

| 维度 | 位置 | 事实 | 依据 | 证据强度 |
|------|------|------|------|---------|
| ③ 边界与重复（C1） | `norms/flow/AGENTS-workbench.md:13`（对照 `norms/agents-defaults.yaml:499-513`） | 轻量通道的白名单（`docs/` · `articles/` · `dev-notes/`）、排除面（台账四册 + `dev-notes/ledger/`）与阈值（`files ≤ 3`、`changed lines ≤ 60`）在规范正文与取值面各写一份；正文自称「阈值取值见 `admission:` 段（可迭代，§六.5）」却仍写死取值。`norms/core/AGENTS-project.md:217` 又称这些值「在那里（workbench §一）维护」，与 workbench 指向 YAML 的说法三处不一（本轮新增） | 根 `AGENTS.md` §六.5「可迭代默认值集中在 `./norms/agents-defaults.yaml`；规范只引用不写死」+ §六.7「同一主题规则正文唯一权威」 | 语义·明确 |
| ④ 内部一致性（C2） | `norms/flow/AGENTS-workbench.md:12-13` | 同节两条互斥：`:12` 把「纯措辞修订 / 单文件文档事实性小修 / 配置值调整 / 代码注释与格式」列为 [禁止] 为此开 change；`:13` 规定「任一线超出即按迭代交付类工作开 change」。例：61 行纯措辞修订同时命中两条（禁开 change 与必须开 change 同时成立）（本轮新增） | ④ 内部一致性（审计通用项口径，`aind-norm-audit/references/audit-standards.md` §④） | 语义·明确 |
| ④ 内部一致性（C3） | `norms/core/retired-names.yaml:43-53` | `and-tidy` 序列项内出现重复 `new` 键：`:48` `new: and-env-ready`、`:52` `new: and-version-release`，两段均缺 `old:`。YAML 解析结果 `retired[9] = {old: and-tidy, new: and-version-release, ...}`（`new` 被覆盖），另有两条旧名登记因缺 `old` 而不存在于解析结果（存量） | 文件头规则「`retired`：旧名 → 现行名；`since` 记录改名生效日期」+ ④ 内部一致性（文件数据与自述 schema 不符） | 语义·明确 |
| ④ 内部一致性（C4） | `norms/core/AGENTS-glossary.md:63`、`skills/aind-workitem-register/references/ledger-standards.md:51` | 退役名 `roadmap` 在活跃面命中 2 处（均以「已退役 / 勿混用」形式出现），两文件均未列入 `retired-names.yaml` 的 `allow` 清单（`check_skill_contracts` rc=1 的确定性输出；存量） | 根 `AGENTS.md` §2.3「`retired-names.yaml` 旧名台账（退役名登记，活跃面 0 命中）」+ `retired-names.yaml` 头部「`allow`：有意保留旧名的文件与原因」 | 确定性 |

## 待人工确认区

| 维度 | 位置 | 事实 | 存疑理由 |
|------|------|------|---------|
| ① 归属与加载（P1） | `norms/agents-defaults.yaml:463-494`；`AGENTS.md:93` | `triggers:` 段以「触碰路径 → 应加载规范」映射承载加载信号；根 §2.3 注记称其只出「应加载清单」、§二 仍是唯一权威；YAML 头也称「[禁止] 当作加载条件的第二份清单（§六.1）」 | §六.1「层成员与触发条件仅 §二 维护，他处只可指针」无「机械信号」豁免明文；该映射是否属「触发条件」的第二种权威需人裁决。依据：根 `AGENTS.md` §六.1；强度：语义·存疑。本轮新增 |
| ② 交叉引用（P2） | `norms/core/AGENTS-test.md:15`、`norms/core/closeout-orchestration.md:16`、`norms/core/safety-redlines.md:51`、`norms/core/verification-pipeline.md:48/54/60/64/65`、`norms/flow/discard-standards.md:116`、`norms/flow/governance-standards.md:81/137` | `check_norms` 的 `norm-ref-direction` 输出 11 条「跨层承载引用嫌疑」；其中 `verification-pipeline.md:54/60/64/65` 与 `governance-standards.md:81` 以「以该节为准 / 见…」把落点、字段、处置、驱动义务委托给触发型文件，未本地完整表述；其余多为红线 / 术语导航，义务已本地陈述 | 需逐条判「承载义务是否本地完整表述、或 A 加载是否保证 B 同时加载」；标准 §六.4 的豁免口径由新文件 §三 给出，属人工复核事项。依据：根 `AGENTS.md` §六.4 引用方向条件 + `norms/core/AGENTS-norm-authoring.md` §三；强度：语义·存疑。全部存量，不在本轮命中面 |
| ③ 边界与重复（P3） | `norms/core/AGENTS-norm-authoring.md:43、52、61`；`AGENTS.md:151、153、155` | 新细则文件在 §二 / §三 / §四 重复根 §六.6 / §六.4 / §六.2 的判据句（如「未核实只能作示例并标未验证」「A 加载 ⇒ B 加载 [必须] 成立」「结尾必备最后更新与版本」），同时自述「不是第二份规则源，§六 各条保留判据句」 | 「承接细则面 + 判据句留根」是否构成 §六.7 所禁的「他处复述」，还是可接受的「摘要 + 细则」结构，需人裁决。依据：根 `AGENTS.md` §六.7；强度：语义·存疑。本轮新增 |
| ⑤ 可执行性（P4） | `norms/flow/AGENTS-workbench.md:12-14`；`norms/core/AGENTS-project.md:217` | 负向面中的「配置值调整（`agents-defaults.yaml` 取值面）」与「代码注释与格式」不在轻量白名单内：既 [禁止] 开 change，又不属「上述小改」可走轻量通道；§5.3 只点名「文档措辞类小改」映射轻量通道，其余负向面改动的提交落盘路径未定义 | 规则「不构成迭代交付类工作」与「免开通道仅覆盖白名单小改」之间有空档，是否允许直接 master 提交无明文。依据：⑤ 可执行性（审计通用项口径）+ `AGENTS-project.md` §5.3；强度：语义·存疑。本轮新增 |
| ② 交叉引用（P5） | `norms/flow/AGENTS-workbench.md:14` | 守卫命令混用基准：`python ../../skills/_shared/scripts/ledger/ledger.py precommit` 以文件所在目录（`norms/flow/`）为基才可达仓库根 `skills/`；同一句内 `check_norms.py` / `check_bom_free.py` 为裸文件名、未给路径。从仓库根执行时前者指向仓库外 | 文档未声明命令执行目录，读者按仓库根执行则不可复现。依据：根 `AGENTS.md` §六.4（相对路径）+ ⑤ 可执行性；强度：语义·存疑。本轮新增 |
| ② 交叉引用（P6） | `norms/core/AGENTS-norm-authoring.md:17`；`norms/flow/AGENTS-test-flow.md:121`；`norms/flow/governance-standards.md:81`；`norms/core/closeout-orchestration.md:16` | 相对路径基准不统一：`./../cli/README.md` 字面落到 `norms/cli/README.md`（不存在，检查器按仓库根归一放行）；`../defaults/agents-defaults.yaml` 在文件基与仓库根基下均不存在（实为 `../agents-defaults.yaml`）；`../../_shared/references/safety-redlines.md` 落到仓库根 `_shared/`（不存在，实为 `skills/_shared/...`）；`../../../norms/flow/...` 字面越出 worktree（检查器归一放行） | 检查器只校验 `AGENTS-*` 引用的存在与锚，且按「剥前导 `./../` 后仓库根相对」归一，故此类引用不报错；仓库内并存文件基 / 仓库根基 / skill 快照基三种写法，何为合规基准无明文。依据：根 `AGENTS.md` §六.4；强度：语义·存疑。存量为主，其中新增 1 处 |
| ③ 边界与重复（P7） | `norms/core/AGENTS-docs.md:154`；`norms/agents-defaults.yaml:443-454`；`skills/_shared/worktree_merge_check.py:985-1020` | 纯文档迭代豁免：规范正文写「仅触及 `docs/`、`articles/`、`dev-notes/` 三类路径」，同一判定所用的「单一权威」取值面 `gate.paths.non_program` 为四类（另含 `openspec/`），实现 `pure_doc_review` 按四类判定 | 规范文本与机械复核口径不一致：含 `openspec/` 的纯文档迭代按实现可通过、按正文不通过；哪一侧为准需人裁决。依据：§六.7（同一主题 / 取值不得强度不一）+ §六.5；强度：语义·存疑。存量 |

## 信息·通用项区

| 维度 | 通用项 | 说明 |
|------|--------|------|
| ⑦ 语言政策 | `norms/flow/AGENTS-workbench.md:13` 的 `files ≤ 3` / `changed lines ≤ 60` | **非不合规**：英文日常词有中文对应（文件数 / 变更行数），但检查器词表只覆盖强调词，且此处属与 YAML 键对应的技术记法；建议汉化以免落入口语式中英夹杂 |
| ⑤ 可执行性 | `skills/_shared/tests/check_lightweight_channel.py:26` 与 `norms/agents-defaults.yaml:513` | **非不合规**（实现侧）：守卫硬编码 `^Lightweight-Channel:` 正则，未读取 `admission.lightweight.trailer` 取值；取值面改动不会改变守卫行为，存在声明 / 实现漂移风险，建议补 parity 校验 |
| ① 归属与加载 | `norms/agents-defaults.yaml:489-490` | **非不合规**：`cli/**` 映射到无条件加载的 `AGENTS-project.md`，信号冗余但不冲突；不影响 §二 权威 |
| ⑧ 时效性 | `norms/core/AGENTS-skill.md:5` | **非不合规**（可更新表述）：Agent Skills 于 2025-10 发布、2025-12-18 起为开放标准，事实成立；2026-10 已捐赠给 Agentic AI Foundation（AAIF）、域名为 agentskills.io，文件未反映治理主体变化。出处：[Anthropic 公告](https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation) |
| ④ 内部一致性 | `AGENTS.md:152`（§六.3） | **非不合规**（建议项）：压缩后未保留旧文「加粗整句强调如 `**[必须] ...**` 不受限」的显式豁免；现文本与检查器行为不冲突（`**[必须] ...**` 不被判红），但读者可能误读，建议补入细则面 |

## 本轮改动复核

### 复核口径

- diff 基底 = merge-base master `cb527d79`..HEAD `9046bf89`；点名命中面 6 文件逐条判读：根 `AGENTS.md`、`norms/agents-defaults.yaml`、`norms/core/AGENTS-norm-authoring.md`、`norms/core/AGENTS-project.md`、`norms/flow/AGENTS-workbench.md`、`docs/reference/norm-map.md`。
- 同 diff 另含 `skills/aind-feature-admit/references/integration-standards.md` 与 `skills/aind-feature-qualify/references/verify-standards.md` 各 +2 行（不在点名命中面）及 openspec / dev-notes 产物；前者已旁证（仅新增「触发面加载清单留痕」义务，判据指向 §2.2 与 `triggers:` 取值，路径基准与所在目录一致），后者按 §六.9 属工作台产物、不入规范审计面。

### 逐文件判读

| 命中面文件 | 本轮改动 | 判读 |
|------------|----------|------|
| `AGENTS.md` | §2.2 增加 `AGENTS-norm-authoring.md` 成员行；§2.3 增加触发机械信号注记；§六 压缩为判据句并按 §六.2/§六.4/§六.6/§六.8/§六.9 指向新细则文件；元数据 4.17→4.18 / 2026-12-09 | **基本自洽，无新增确证**。层归属与目录双向一致（check_norms 0 error）；新增指针目标 `AGENTS-norm-authoring.md §二/§三/§四/§一` 均存在；元数据合规。关联待确认 P1（`triggers:` 归属）、P3（细则承接复述） |
| `norms/agents-defaults.yaml` | 末尾新增 `triggers:`（12 条路径映射）与 `admission.lightweight`（白名单 / 排除面 / 阈值 / trailer）两段；YAML 可解析 | **取值面本身合规**（注释声明只承载取值、判据正文指向 §2.2 / workbench §一；`check_lightweight_channel` 能读取）；但 `admission` 取值与 workbench 正文形成双份（C1 的另一侧），`triggers` 归属待裁决（P1） |
| `norms/core/AGENTS-norm-authoring.md` | 新增文件（79 行）：准入三问细则、事实纪律、引用方向、元数据、元规则增删流程；类型 / 归属 / 加载条件 / 版本 1.0 / 最后更新均齐备 | **部分待确认，无新增确证**。路由 / 加载声明与 §2.2 一致，章号连续，模态与语言检查通过；`./../cli/README.md` 路径写法异常（P6）；§二/§三/§四承接待裁决（P3） |
| `norms/core/AGENTS-project.md` | §5.3 团队约定新增「开发工作」定义 + 文档措辞类小改指针；元数据 4.6→4.7 / 2026-12-09 | **基本自洽，但维护位置表述失真**：新增行称白名单 / 阈值 / trailer「在那里（workbench §一）维护」，而 workbench 又称取值在 `admission:` 段——随 C1 判读；与 workbench §一 的互指方向正确 |
| `norms/flow/AGENTS-workbench.md` | §一 新增「准入负向面」「规模阈值」「免开通道（轻量通道）」三条 + 互指条；元数据 2.22→2.23 / 2026-12-09 | **不通过（本轮引入 2 条确证）**：C1（取值重复 / 写死）、C2（:12 与 :13 互斥）；另有 P4（负向面落盘空档）、P5（命令基准）关联 |
| `docs/reference/norm-map.md` | §3 主题清单新增「规范写作判据」行；最后更新 2026-12-09；版本保持 1.0.0（`docs/` 版本 = 生效产品版本，符合 §1.4 语义） | **通过**：行内容与 §二 / 目录三方一致（check_norm_map 49/49），只做索引未复述正文；无新增问题 |

### 四轴自洽性小结

- **正文与元规则**：本轮复核四轴（正文与元规则 / 路由表 / 元数据 / 语言政策）中，路由表与元数据自洽（层归属 0 error；各文件单条「最后更新 / 版本」；版本格式 AGENTS 系 x.y、docs 系 x.y.z）。正文与元规则不自洽集中在 workbench §一：C1 违反 §六.5 默认值分离、C2 违反 ④ 内部一致性；新细则文件的复述边界待裁决（P3）。
- **元数据**：6 个命中面文件的「最后更新 / 版本」均唯一且格式合规、无重复行；其中 norms 侧文件的类型元数据齐备（`docs/reference/norm-map.md` 属 docs 索引，不适用 `> 类型` 面）。
- **语言政策**：检查器三项 0 error；无 `SHALL` / `MUST`、无加粗承载模态；新增文本中的 change / skill / trailer / master / worktree 等为保留术语；I1 为建议性记法问题，不判不合规。
- **结论**：本轮改动**引入 2 条确证问题（C1、C2）**，另有 4 条待确认关联（P1、P3、P4、P5 与本轮正文直接相关）；不是纯存量问题，内容面不满足准入条件。
