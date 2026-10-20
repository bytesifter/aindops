# Design

## Context

动机见 `proposal.md` 的 Why。设计只需要记住三个现状约束：

- 顺序目前有四个陈述点（test §4.3、deploy §三、qualify 步骤表、admit 集成验证），其中只有 test §4.3 是正确的；两个执行方都在 build 之后才跑 unit。
- 仓库的规范引用实际是**根相对**约定（`check_norms.py:138-141` 对 `./norms/...` 一律按仓库根解析，`base_dir` 参数未使用），但这个约定没有声明，也没有检查器扫 skill。
- 共享契约层已有先例：`base-definition.md`（未写死的手段裁决）、`classify-contract.md`（判定引擎契约）、`safety-redlines.md`（安全地板）。新契约放在同一层，不另起一套。

`skip_specs: true`：两个 skill 的 spec 是采用声明 + 指针，不承载执行顺序；本次是实现对齐，不改 spec 级要求。

## Goals / Non-Goals

**Goals:**

- 让验证顺序只有一个权威（共享契约），且该权威只拥有**约束**，不拥有语义。
- 让 qualify / admit 都按「unit 先于 build」执行，且档位差异留在各自 skill。
- 让规范只保留跨项目不变量与入口接口，不再持有 AndOps 编排。
- 用确定性检查器防回归，并显式声明 / 校验 skill → 规范的引用基准。

**Non-Goals:**

- 不修证据定义副本（2N+1、`summary.json` 字段、模板 / gate 的第二份定义）；另立 change。
- 不处理 deploy 规范点名 skill（`and-machine-manage` / `and-env-ready` 等）；那是 deploy 规范定位的独立裁决。
- 不处理 spec 里的第四份定义（如 `and-feature-qualify/spec.md` 的证据段）；另立 change。
- 不处理清理流程在 admit / tidy / discard / safety 之间的副本；另立 change。
- 不改入口动词、退出码、CLI、运行时。

## Decisions

### D1：契约写约束，不写脚本

契约只拥有四件事：

1. **偏序**：`unit < build < up < systest < e2e`；
2. **前置闭包**：选中的步必须有满足偏序的前置；
3. **失败即停**：任一步 `fail` → 后续不执行，记 `not_executed`；
4. **证据产出点**：unit / systest / e2e 各产出一份证据，形状见 test §3.2。

它**不**规定「每次跑满五步」。档位选子集，子集对前置封闭：

| 场景 | 表达 |
|------|------|
| unit-only | 选 `{unit}` |
| 无环境 / 环境未就绪 | 选 `{unit}`，环境步 `not_executed` |
| 某层不适用 | 该步状态 `not_applicable`，节点不删除 |
| 全量 | `{unit, build, up, systest, e2e}` |

**替代方案**：固定 V1-V5 脚本。否决理由：unit-only、无环境、not_applicable 都要特判，契约会变成第二本流程手册；且与 `AGENTS-skill.md` §四「不变量写死、手段交 AI」不一致——顺序是不变量，「这轮跑哪几步」是激活/档位决定的手段。

### D2：前置是「有效证据」，不是「上一步刚跑过」

- build 的前置是「unit 有有效证据」：本轮执行，或同 `code_fingerprint` 的既有 `pass`。
- 指纹失效（代码改动）→ unit 必须重跑，build 不得先发生。
- 指纹语义归 `AGENTS-test.md` §3.2，契约只引用，不复述。

**替代方案**：每步强制本轮执行。否决理由：代码未变时重复跑 unit 没有收益，且与证据契约的「指纹不变即有效」不一致。

### D3：契约只认步骤身份，不认语义

步骤用层 / 入口动词标识；契约定义关系与停止点，以下全部指针引用：

| 语义 | 权威 |
|------|------|
| 层定义、义务 2N+1、证据形状、状态语义、早停原则 | `AGENTS-test.md` §1.1 / §1.2 / §3.2 / §4.3 |
| 动词、退出码、`--app` | `AGENTS-deploy.md` §三 |
| 就绪三态 | `AGENTS-deploy.md` §七 |
| 不可逆动作 | `skills/_shared/references/safety-redlines.md` |

契约的头部必须列出这些指针与「本文件不复述」，与 `verify-standards.md:80` / `machine-standards.md:18` 的既有写法一致。

### D4：档位归 skill，契约不认识档位名

- qualify 的 `layers`、admit 的 `delivery` 由各自 skill 映射到步骤状态；契约只认 `unit / build / up / systest / e2e`。
- admit 的 `smoke` 档位与入口 `smoke` 动词同名，且后者明确「禁止作为测试证据」。本 change 把档位改名为 `unit-only`，入口动词不动。

### D5：规范只留约束与接口

`AGENTS-test.md` §4.3 保留：

- unit 先于 build，失败即停，[禁止] 继续构建生产镜像；
- 跑 unit 的镜像 ≠ 生产镜像；
- systest 跑在构建产物上，[禁止] 另起源码镜像。

移除：五步序列；§1.2 第 43 行与 §4.3 重复的「便宜在前」`[推荐]`。

`AGENTS-deploy.md` §三保留：

- `test --layer` 的动词 / 退出码 / `--app` 接口；
- 「unit 不依赖环境」这一接口事实；
- 测试镜像与生产镜像分离的指针（§4.3 仍持有该约束）。

移除：`test --layer unit` 的 `[推荐] 构建前执行（见 §4.3）`。

**替代方案**：规范保留一个指针指向契约。否决理由：规范不需要序列也能完整；N→S 指针会让规范依赖 skill 文件来表达一条非规范规则。规范只写「由执行方编排」即可。

### D6：引用基准显式化并检查

- 契约与所有引用规范的 skill 标准文件加一行：「引用基准：AndOps 仓库根（`norms/...`）」。
- 新增检查器按仓库根解析 skill 里的 `norms/AGENTS-*.md` 引用，并校验章节锚。
- 5 个「不依赖项目规范体系」的头部改为：「本文件随 skill 分发；规范语义依赖 AndOps 规范体系（根相对引用），本文件只写编排。」

**替代方案**：把 `./norms/...` 全改成新记法。否决理由：仓库实际已是根相对，改记法只增加 churn；缺的是声明与检查。

### D7：用检查器防回归，不扩 `and-norm-audit`

新增 `skills/_shared/tests/check_verification_pipeline.py`（TDD）：

- 契约存在，且包含偏序、闭包、停止点、指针；
- qualify / admit 引用契约；
- skill 里不再出现「build 之后跑 unit」的顺序自述（按关键短语 + 契约引用检测）；
- 契约的步骤集合覆盖 deploy §三的 `test --layer` 取值；
- skill → 规范引用可解析、锚点存在。

**替代方案**：扩 `and-norm-audit`。否决理由：它的输入是规范体系，跨层语义审计是另一件事；本 change 只需要确定性守卫。

### D8：迁移顺序不可反

`契约 → skill → 规范 → 检查器 → 副本同步 → 重跑审计`。

§4.3 是目前唯一正确的顺序陈述；在契约和 skill 接好之前删它，会把唯一正确的来源删掉。

## Risks / Trade-offs

- **契约变成第二本流程手册** → 契约只写关系 / 停止点 / 证据产出点；所有语义用指针；检查器对疑似复述给出告警。
- **档位与闭包漂移** → 档位映射留在 skill，范围小；检查器校验子集满足偏序。
- **证据复用掩盖代码变化** → 前置绑 `code_fingerprint`；失效规则归 §3.2；gate 已按指纹判定。
- **规范读者失去「为什么」** → §4.3 保留约束与一句理由（便宜在前、失败即停），只移除序列。
- **5 个头部改动波及无关 skill** → 只改声明句，不改行为；检查器校验基准声明存在。
- **在飞 change 同文件** → `fix-qualify-completeness-gate-determinacy` 全部任务已完成但未归档，且 proposal 里写的是旧路径 `and-qualify`。开工前先归档 / 确认其编辑已在 master；本次改 §三 / §六，它改 §二，避免同段并行。
- **`check_no_action_verbs.py` 的声明大于实现** → 它只禁 4 个字符串，新契约会合法出现 `build` / `up` / `test`。本 change 只把 docstring 说清（或加契约例外），不扩 denylist。
- **`check_norms.py` 的 `base_dir` 死参数** → 本 change 可顺手删除或注明「根相对」；不改变检查结果。

## Migration Plan

1. 新增 `skills/_shared/references/verification-pipeline.md`（契约 + 指针 + 基准声明）。
2. 改 qualify：步骤 6/7 收成「按契约验证」；unit（V1）在当前 worktree 先跑，再进目标机 setup；删除内联顺序；保留 `layers` 映射。
3. 改 admit：集成验证引用契约；`smoke` 档位改名 `unit-only`；删除内联顺序。
4. 修剪 test §4.3 / §1.2、deploy §三。
5. 加检查器 + 单测（先写失败用例）。
6. 改 5 个头部 + 补基准声明。
7. `and update` 同步 `.opencode/skills/`；跑 `check_skill_copy_sync.py`。
8. 跑既有检查器 + 新检查器；重跑三轴审计。
9. 回滚：本 change 无数据 / 运行时状态；回退文件即可。

## Open Questions

无。`warm` 作为 build 前的可选钩子、G0 作为环境步前置门，均已在 D1/D3 内定；证据副本、deploy 规范定位、spec 第四份定义另立 change，不阻塞本设计。
