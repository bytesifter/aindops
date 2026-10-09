# Design

## Context

动机与问题见 `proposal.md - Why`。设计所需的现状（本轮实测 + 源码）：

- **安装是机械的**：`cli/src/opencode.ts` 的 `deploy()` 依次执行 `copyAgentsMd` / `deployCommands` / `copySkills` / `deployDeclaration` / `deployMachinesFace` / `deployManifest` / `pruneStale`——全是确定性文件动作。`deployDeclaration()` 从 `cli/templates/andops.yaml.template` 生成（`active: ""`），`deployMachinesFace()` 只 `mkdir` + `.gitkeep`：**留下空声明面，不做语义判断**。
- **下游"有面无人"**：`deployMachinesFace()` 无条件执行（含下游项目），而唯一消费者 `and-machine` 是 `metadata.distribute:false`（`and-machine` 仅 andops，见 `openspec/specs/and-machine/spec.md`）。
- **就绪处置只"提示 + 记账"**：`norms/AGENTS-deploy.md` §七 就绪三态（① 未声明 / ② 未就绪 / ③ 无运行时）由 `and-qualify` / `and-admit` 的 `ensure-ready` 消费，"未就绪 → 提示 + 环境层测试记「未执行」，不阻断闭环"。
- **环境层长期空转**：`dev-notes/test-reports/*/`、`dev-notes/governance/*` 大量记「未执行 / 不适用」。
- **迭代层目录**：`dev-notes/` = governance / requirements / proposals / test-plans / test-reports / analysis（`norms/AGENTS-docs.md` §1.8）。
- **skill 落点**：`skills/<name>/`（含 `SKILL.md` + `references/`；`cli/README.md`）。
- **CLI 按目录发现**：`listSourceSkills()` 遍历 `skills/` 下 `and-*`，新增 skill **无需改 CLI**。

## Goals / Non-Goals

**Goals:**

- 提供一个新的**智能**自理能力：对 AndOps 在一个项目里的落地做自检（判定适用性、语义自洽、契约质量），并**引导配置完成**，使其他 and-* skill 真正可用。
- **可分发**：下游项目 `and init` / `and update` 即得，自检自用（与 `and-machine` 相反）。
- 产出**就绪度报告**，补上"工具装好 → 环境可跑"之间缺失的承重件与证据。

**Non-Goals:**

- **不**做机器写动作（供给 / 修复 / 回收）——归 `and-machine`。
- **不**重复机械安装动作（装文件 / 删退役 / 刷指针）——归 `and` CLI。
- **不**在本 change 改 `and-qualify` / `and-admit` 的门禁强度（见 Open Questions）。
- **不**涉及生产部署 / 发布（`and-release` 占位）。

## Decisions

### D1：机械 / 智能是主轴——分属 `and` CLI 与 `and-doctor`

`and init` / `and update` 是确定性、固定、幂等的机械动作；`and-doctor` 是语义、自适应、给判断的智能动作。二者**不重叠**：机械层不判断，智能层不搬文件。新 skill 落在"AndOps 自理域 × 智能"这一空白格。

- 理由：这是用户明确的分工律；也是"新 skill 为何不是 CLI 子命令"的答案——`and update` 固定，且它的机械动作不适合做语义引导。
- 备选"给 `and` CLI 加 `doctor` 子命令"——否决：CLI 能做机械检查，但**适用性判定 / 语义自洽 / 根因推理 / 自适应引导**是知识活，属 skill 层。

### D2：独立 skill，不并入 `and-machine`

`and-machine` 的对象是**机器**（机器域写动作，仅本仓、用户输入驱动、破坏性）；`and-doctor` 的对象是**AndOps 在项目里的落地**。域正交，合并会把"装系统"和"装插件"混为一谈。

### D3：可分发——顺带盘活下游 `machines/` 空壳

`and-doctor` 可分发（缺省 `distribute: true`），下游自用。它引导下游填 `.opencode/andops.yaml` 与 `machines/<active>.env`，使 `deployMachinesFace()` 建的声明面**名正言顺**：**配置声明面归下游智能 skill，机器写动作归 andops 的 `and-machine`**。这是本 change 对既有结构矛盾（下游有面无人）的正面回答。

### D4：作用对象与边界

作用对象 = 当前项目的 AndOps 落地（工具面 / `.opencode` 声明面 / 环境前置）。边界红线：

- 机器写动作 → `and-machine`（[禁止] 本 skill 直连集群 / 机器）。
- 机械安装动作 → `and` CLI（[禁止] 本 skill 自行拷贝 / 删除 skill 文件）。
- [禁止] 跨项目读其他项目仓的机器配置（对齐 `machine-standards.md` §三的"项目内部闭环"），除**按 AGENTS.md 指针只读**源仓库版本 / 清单用于漂移比对（见 D8）。

### D5：只读自检阶梯 + 语义判定

自检**只读**，逐面判定（绿 / 红 + 原因）：

```
 阶   面            检查点
 ─────────────────────────────────────────────────────────────
 L0  工具面/漂移    manifest（cliVersion / faces）↔ 本地副本；commands / skills 是否齐
 L1  指针面         AGENTS.md 存在且指向有效（可解析出源仓路径）
 L2  声明面         .opencode/andops.yaml 存在；active 非空
 L3  机器声明面     machines/<active>.env 存在；必填键齐（CARRIER/HOST/SSH_USER/...）
 L4  部署面(项目侧) deploy/deploy.sh 存在；五动词契约
 L5  前置面         本机 bash / ssh；目标机可达；~/.ssh 密钥就位
 L6  机器运行时     runtime / k8s / registry / buildkit（只读探，委托）
```

**智能落在机械层给不了的三处**：

```
 A 适用性      该项目是否需要环境配置？（文档 / 规范类项目 → 环境层「不适用」，不引导）
 B 语义自洽    active ↔ machines/<active>.env 对应；机器键自洽（HOST↔REGISTRY↔BUILD_HOST）、
               不混入项目派生项（判据见 machine-standards §三）
 C 契约质量    deploy.sh 是否真实现 5 动词「语义」（check --json 凭据 reason / 退出码语义）
```

- 理由：`A` 尤其关键——本仓数十份报告记「未执行」，其中**规范仓"不适用"是正确判定**，机械脚本分不清「不适用」与「漏配」；智能层才能裁掉不适用的，避免瞎引导。

### D6：引导分档 + 安全红线

对红项分档引导，强度递增、边界清晰：

```
 档   动作                                      边界
 ─────────────────────────────────────────────────────────────
 诊断  说明问题与原因                           永远、只读
 幂等  代跑 `and update` 回填 / 生成骨架文件     经确认；[禁止]覆盖项目已有值
 人工  输出「要填什么 / 放哪里」清单             机器事实 / 密钥 / 入口实现由人做
```

[禁止] 破坏性动作（机器回收 / 重建等）——交 `and-machine`（用户输入驱动）。

### D7：就绪度报告为读面

报告 SHALL 以**读面**产出（人读 + 可选 `--json`），与既有"就绪读面"惯用法对齐（`deploy check --json`、`and-machine` 的 `check.sh`）。默认**不强制落盘**；需持久证据的场景由消费方（如 `and-qualify`）纳入其 `dev-notes/test-reports/`。持久化的独立落点留待 Open Questions。

### D8：下游"源可达性"口径

漂移比对（L0）区分两级：

- **自洽自检**（不需源仓）：manifest ↔ 本地副本一致性，永远可做。
- **源比对**（需源仓）：按 `AGENTS.md` 指针解析源仓路径，**可达**才比对版本 / 清单；不可达 → 记「源不可达，跳过源比对」，不臆断、不失败。

- 理由：对齐 `and-machine` 的跨仓克制；下游不一定持有源仓。

### D9：幂等 · 可重入

自检为**随时可跑**的就绪探针 + 引导器（非一次性 wizard）：环境会漂移（重启 / 密钥过期 / `and update` 后 manifest 变），故每次执行都全程重判，修复动作幂等。

### D10：行为标准落 skill 内部

自检阶梯、语义判据、引导分档、边界红线的**唯一权威**为 `skills/and-doctor/references/`（随 skill 分发）；`openspec/specs/and-doctor/spec.md` 仅作采用声明与指针（对齐 `and-machine` / `and-qualify` 的 spec 体例）。

## Risks / Trade-offs

- [与 `and-norm-audit` / `and-implementation-audit` 边界模糊] → 明确分工：前者审计**文档体系 / 实现自洽**，`and-doctor` 审计 **AndOps 落地 + 环境就绪**；互不复述判据。
- [下游源不可达导致漂移漏报] → D8 两级口径，记原因不失败。
- [误判适用性（该引导的判成"不适用"）] → 判定保守 + 理由留痕；存疑交人（停下报告）。
- [幂等修复误改项目配置] → 经确认 + [禁止] 覆盖项目已有值（对齐 `deployDeclaration` 的"不覆盖项目值"）。
- [`and-doctor` 自身以副本分发、可能漂移] → L0 用 manifest 版本检测自身旧版。

## Migration Plan

- 无破坏性；纯新增（skill + spec + 文档）。
- 落地：新增 `skills/and-doctor/`；下游经 `and update` 分发；`docs/` 登记。
- 回滚：删除 `skills/and-doctor/` 并 `and update` 清理即可（`and-` 命名空间受管）。

## Open Questions

- **是否成为 `and-qualify` 的前置门禁（承重）**：即"环境不就绪则有运行时产物 → 阻塞"。本 change 不改；若采纳，另起 change 改 `and-qualify` / `AGENTS-deploy` §七。
- **就绪度报告的持久化落点**：默认读面（D7）；若要独立落盘，落 `dev-notes/` 的哪个子目录（现有 governance / analysis，或新目录需同步 `AGENTS-docs.md` §1.8）。
- **最终 skill 名**：本 change 暂用 `and-doctor`（对齐 `openspec doctor` 语感）；若定其他名，需同步目录、spec 路径与文档。
