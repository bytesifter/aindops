# Proposal

## Why

收口与看管三件套（`and-qualify` / `and-admit` / `and-tidy`）的契约在多层**各自复述、彼此越权**：同一主题（master 脏、部署 seed、会话闲置阈值）在共享契约、skill 标准、编排层多处给出**强度不一**的规则，任一侧单独演进即漂移。已经观测到三个长期不收敛的病症：

- **master 脏死锁**：`classify-contract` 判「`add -A` 收口提交」，`integration-standards` 判「仅本次产物、禁止 `add -A`、超范围停下」——同一状态两个相反动作，且 `and-admit` spec 又是第三种口径（按 in-progress 锚点提交）。归属缺口导致脏 master 无人认领。
- **seed 契约漂移**：`deploy-contract`（v2.0）定义 seed 接口，项目 `deploy/deploy.sh` 仍是 worktree 推导，契约与实现无版本绑定。
- **声明面无生产者**：`.opencode/andops.yaml` 被 7 处契约引用为默认值/活跃环境声明面，但 `and init`/`and update` 都不创建它，且文件当前根本没有契约引用的 `skills.and-tidy.idle_days` 键（空头引用）。存量项目只能 `update`，永远收不到新声明面 → 环境层永久「未执行」。

根因不是缺某条规则，而是**缺"权威边界"与"生产者"这两条约束**：`_shared` 引擎越权承载策略/动作、同一主题多处复述、声明面无生产者。本变更修这条根因（R1），不涉及悬停态/出域上抛等生命周期问题（R2，另案）。

## What Changes

- **建立分层判据**：统一「状态→机制·契约、动作→策略、数值→项目声明、编排→SKILL」的分层判据（本变更采用的判据，见 `design.md` D1），消除跨层复述与越权。
- **master 收口单一权威**：收口动作唯一归 `and-admit`（integration-standards）；`classify` 只输出 `{dirty, owner}`，删除动作正文。**BREAKING**：`classify-contract` 不再含 `add -A` 与执行动作。
- **默认值唯一声明（方案 A）**：`skills.and-tidy.idle_days` 声明到 `.opencode/andops.yaml`（项目可覆盖）；团队默认值寄于 CLI scaffold 模板；`worktree_classify.py` 去掉内嵌常量、`--idle-days` 改必传。**BREAKING**：机制层不再有兜底默认。
- **新增声明面投递机制**：新增 `.opencode/.andops-manifest.json` 记录部署面与版本；`and init` scaffold `.opencode/andops.yaml`（含 `active` 占位与 `skills` 段）；`and update` 对存量项目 backfill 缺失声明面并校验键、**不覆盖项目值**。**BREAKING**：`and update` 的安全边界由「仅 `and-*` 前缀」扩为「`and-*` 前缀 ∪ 声明面白名单」。
- **部署面准入规则**：新增部署面/声明面须同时具备 init（新建）与 update（backfill+校验）双通道并登记清单，否则存量不可达。
- **契约一致性校验**：新增四项确定性检查（动作动词 / 散落默认 / 空头键 / 副本同步）。
- **复述改指针**：执行入口门禁、会话活跃公式、处置类型、部署未就绪三态等主题的复述正文改为指针引用唯一权威。

## Capabilities

### New Capabilities

（无新增能力：本变更的声明面投递行为归属既有 `andops-cli` 能力，不新造近义能力。）

### Modified Capabilities

- `andops-cli`: 新增「项目声明面部署」要求——`init` scaffold `.opencode/andops.yaml`、`update` backfill 缺失声明面 + 键校验 + 写 `.andops-manifest.json`；修改「update 幂等更新」要求的安全边界以纳入声明面白名单。
- `and-admit`: 修改「master 收口提交（M 链）」要求——收口范围限定本次运行产物，超出本次产物（历史滞留/他人改动）时停下报告，不再按 in-progress 锚点整体提交。

## Impact

- **skill 契约**：`skills/_shared/references/*-contract.md`（classify/inventory/gate/deploy/safety）、`skills/_shared/*.py`（classify 去常量、必传参数）、`skills/*/SKILL.md`（义务去复述）、`skills/*/references/*-standards.md`（去复述改指针）。
- **CLI**：`cli/src/`（init/update + 声明面 backfill + manifest）、`cli/templates/`（新增 `andops.yaml.template`）。
- **项目声明面**：`.opencode/andops.yaml`（本仓库自身也需补齐 `skills.and-tidy.idle_days`）。
- **OpenSpec spec**：`openspec/specs/andops-cli`、`openspec/specs/and-admit`。
- **部署影响**：存量项目需执行一次 `and update` 以 backfill 声明面与 manifest（唯一存量通道）。
- **非目标**：R2（悬停态与出域上抛、会话时间信号契约、`and-tidy` 的 `only` 定点回收）不在本变更范围，另案处理。
