# Tasks

## 1. 权威层定义与主语（阶段 A）

- [x] 1.1 `docs/charter.md`：§一定位换定义句「AINDops 把团队的研发规范和 AI 执行能力装进项目，让产品迭代从需求跑到交付。」并补五环主语句（五环 = AINDops 自身的产品生命周期；其他产品借用环能力）；§二补双身份句（平台身份 = 能力可借用 / 产品身份 = 自举）；§三发布 / 运营两行对象与负责改使用口径；§六语义边界表加「产品」行；§七发布 / 运营现状改「模板已定义；使用运营未建」。验证：`check_docs.py` 绿；首屏 grep 无「可判定」「闭环」
- [x] 1.2 `docs/architecture/system-model.md`：§2 坐标系加产品主语注记；§3 五环表「发布 / 运营」两行按 proposal 语义改写（运营对象 = 使用行为）；§4 环间接口「运营 → 定义 = 事故、反馈、使用证据」核对不动；§9 skill 投影注记「发布 / 运营为占位，不计入 28」。验证：`check_docs.py` 绿
- [x] 1.3 `docs/reference/loops.md`：§5 发布环重写（目的 = AINDops 版本发布；发布能力未来可借）；§6 运营环按八项判据重写（对象 = 安装实例 / 使用行为 / 使用成本 / 使用事故 / 使用反馈；触发；门 = 事故决策 + 预算阈值；终态 = 反馈登记 + 事故有结论；接口）。验证：`check_docs.py` 绿；八字段齐备
- [x] 1.4 投影同步：`docs/reference/objects.md`（分发对象注记 + §8 release 处置行）、`docs/architecture/compatibility.md`（§7 版本线主语 = 每产品实例；§9 端口归属）、`docs/architecture/deployment.md`（§5 发布环物理提升 = AINDops 制品经发布 adapter；`deploy.sh` 仍测试域）、`docs/reference/skill-map.md`（§2.4/2.5 改模板 + 实例写法；§4 占位措辞）、`docs/user-guide/operator.md` §6、`docs/getting-started/quick-start.md` §4、`docs/concepts/product-philosophy/README.md`（「闭环不完整」表述改「模板已定义；AINDops 实例未建」）、`docs/README.md` 地图行。验证：`check_docs.py` 绿；`docs/README.md` 链接可达
- [x] 1.5 README 首屏：标题与标语行替换为定义句（可选短标语位），「工作方式」示意图加使用运营回流箭头；全文 `AndOps` → `AINDops`。验证：首屏与 spec 文本一致；`grep -c "可判定\|闭环"` 首屏段为 0

## 2. 名字迁移（活跃面，阶段 A 后半）

- [x] 2.1 `docs/**` 活跃面替换：`AndOps` → `AINDops`、路径词 `andops` → `aindops`、`ANDOPS_REPO` → `AINDOPS_REPO`（含 `docs/reference/**`、`docs/technical/**`、`docs/user-guide/**`、`docs/get-started`→`getting-started/**`）。验证：docs 活跃面旧名 grep 零命中（豁免清单外）
- [x] 2.2 `norms/**` 文本替换 + 根 `AGENTS.md`（版本提 4.17、最后更新当日）+ `openspec/config.yaml` context（`@andops/cli` → `@aindops/cli`、装配面段 `aindops.yaml`）；`norms/agents-defaults.yaml` 路径词。验证：`check_norms.py` errors=0；活跃面旧名 grep 零命中
- [x] 2.3 norms/core 契约改后重生成 `skills/_shared/references/` 同名快照（evidence / lifecycle-object / host-boundary 等）。验证：`check_core_snapshot.py` 绿
- [x] 2.4 `skills/**` 文本替换（各 `SKILL.md` description / 正文 + `references/**`），逐 SKILL 提升 frontmatter `version`（x.y 修订号）；`skills/_shared/templates/**` 同步。验证：`check_skill_contracts.py` 0 命中；`check_skill_copy_sync.py` 0 不一致
- [x] 2.5 `deploy/**` 文本（README / 注释 / 测试文案）替换；入口动词与函数名不动。验证：`deploy/tests/entry-contract.test.sh` 离线组通过（本机可跑部分）；旧名 grep 零命中

## 3. CLI 与声明面（阶段 B，BREAKING + 兼容）

- [x] 3.1 `cli/package.json`：`name` → `@aindops/cli`（version 提升）；`README` 安装命令更新并注明旧包 deprecated。验证：`npm run build` 成功；包名 grep 全绿
- [x] 3.2 `cli/src` 常量迁移：声明文件名 `andops.yaml` → `aindops.yaml`（读取兼容旧名 + 一次性 stderr 告警）、`ANDOPS_REPO` → `AINDOPS_REPO`（旧名回退 + 告警、新名优先）、主目录 `~/.andops` → `~/.aindops`（旧根回退读 + 告警）；所有写路径只产新名。验证：`node --test`（args / paths / installs / manifest / dsh 等套件）全绿，新增「旧名读 + 告警」用例
- [x] 3.3 `cli/templates` 生成面：`and init` / `and update` 产出 `aindops.yaml` 与新 env 名，生成文档同步；旧装配面升级路径（读旧 → 写新）留告警文案。验证：模板渲染快照测试通过；init 沙箱产物含 `aindops.yaml`
- [x] 3.4 本仓自用装配面迁移：`.dsh/andops.yaml` → `.dsh/aindops.yaml`（`skills.and-env-tidy.idle_days`、`and-localenv` deny_list 中 `~/.aindops\evidence` 路径同步）。验证：声明面读取正常（`declaration_root` / env-diagnose 读面或手工核）；`check_declaration_keys.py` 绿

## 4. 主目录守恒迁移（阶段 C）

- [x] 4.1 `~/.andops` → `~/.aindops` 迁移：文件数与字节数守恒核对留痕（落迭代 `test-reports/`）；失败即回退读兼容。验证：前后计数一致；raw evidence 原始件在新根可达（manifest sha256 抽验）
- [x] 4.2 环境引用更新：本机脚本 / 声明（`exec-env.local.env`、机器声明面如涉及 `ANDOPS_REPO` / `~/.andops`）改新名。验证：`env-ready` 读面（或对应 `check --json`）无旧名引用

## 5. 守卫与收口（阶段 D）

- [x] 5.1 活跃面旧名残留守卫：静态断言（落 `check_docs.py` 或 `_shared/tests/` 独立脚本，实现期择一），豁免清单 = `dev-notes/**`、`openspec/changes/archive/**`、`articles/**`、`node_modules/**`、`cli/dist/**`、`cli/package-lock.json`、`.dsh/` 镜像、`.agents/worktrees/**`、保留面 `and` / `and-` 词。验证：构造含旧名的临时文件被报红、历史面不报红
- [x] 5.2 检查器全量回归：`check_docs` / `check_norms` / `check_skill_contracts` / `check_core_snapshot` / `check_bom_free` / `check_stray_files` / `check_skill_copy_sync` / `cli npm test`。验证：全绿留痕（unit 层证据）
- [x] 5.3 下游迁移指引：`docs/user-guide/project-owner.md` 与 `docs/getting-started/installation.md` 增「旧装配面升级（andops → AINDops）」段：`and update` 自查清单 + 告警口径 + 窗口期说明。验证：文档存在且命令可按文执行（--dry-run 口径）
- [x] 5.4 三件套与测试证据：迭代 `requirements.md` / `design.md` / `test-plan.md` 按本轮产物起草（`and-iteration-draft`），test-stances 按分层表态。验证：`docs_triad` 门禁判定 ok
- [x] 5.5 提交与推送分支（qualify 流程按仓内收口规范执行）。验证：分支推送成功、门禁 `allowed=true`

## Workflow follow-up

- admit 归档阶段：按台账规则关闭 D-43（关闭依据 = 本 change + 三件裁决结果：名字 AINDops / 展开 AI Native DevOps / 迁移面见本 change design D4-D5）。
- 下游五仓各自 follow-up 迭代：`and update` 升级装配面（各仓自理，不在本 change）。
- npm `@andops/cli` 标 deprecated 与 `@aindops/cli` 首发属发布动作（D-03 域），本 change 不执行。
