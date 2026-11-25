# Tasks

> 迭代内顺序：本 change 排在 4 个小 change（F-125 / F-130 / F-144 / F-62）之后、F-104 之前；每个阶段独立提交、独立验收。

## 1. 核心层搬家与快照机制

- [x] 1.1 建 `norms/core/`，用 `git mv` 迁入 `base-definition.md`、`safety-redlines.md` 与 17 份 `*-contract.md`（共 19 件）；内容不改。
- [x] 1.2 新增 `skills/_shared/sync_core_snapshot.py`：读 `norms/core/` 19 件，写 `skills/_shared/references/` 同名快照，头行写 `<!-- andops:snapshot from norms/core/<file> @ <sha256-12> -->`；幂等（内容未变不写）。
- [x] 1.3 生成首版快照并提交；确认 `skills/_shared/references/` 文件名与相对路径未变（`git diff --name-status` 只应出现内容差异）。
- [x] 1.4 新增 `skills/_shared/tests/check_core_snapshot.py`：双向对拍（权威 → 快照、快照头哈希 → 权威），红时报「快照过期 / 快照被手改」；纳入收口套件命令清单。
- [x] 1.5 验收：`python skills/_shared/tests/check_core_snapshot.py` rc=0；`python skills/_shared/tests/check_norms.py .` rc=0；全仓 `safety-redlines` 引用数为 141（与迁移前一致，零改动）。

## 2. 根路由与文件头

- [x] 2.1 重写根 `AGENTS.md` §二：四层归属表（`归属层 | 文件 | 加载条件 | 可改性`），加载条件（横切 / 程序项目 / 文档项目 / 触发）降为列值；覆盖公式写明（项目 > 默认 > 流程 > 核心，核心不可覆盖）。
- [x] 2.2 改写 13 份 `norms/AGENTS-*.md` 文件头的「归属：…」行至新层语义。
- [x] 2.3 校正 `docs/architecture/system-model.md` §2「层 = 规范 / 契约 / 能力 / 流程 / 载体」与层数引用；`docs/reference/` 相关行同步。
- [x] 2.4 加限定语消除术语撞车：`docs/architecture/compatibility.md` §2「扩展层」→「架构扩展层」，本模型称「规范项目扩展层」，两处互指。
- [x] 2.5 验收：`check_docs.py` rc=0；根 §二 不再出现「横切层 / 程序项目层 / 文档项目层 / 触发层」作为**层**的表述（只作列值）；全仓 `grep "归属：触发层"` 0 命中。

## 3. 分层迁移与引用重写

- [x] 3.1 拆分 `norms/core/AGENTS-code.md`：通用规则留 `norms/core/`，§三 六节拆为 `norms/defaults/code-ts.md`、`code-vue.md`、`code-java.md`、`code-spring-cloud.md`、`code-python.md`、`code-go.md`，每份带 `<!-- andops:default-norm -->` 头。
- [x] 3.2 拆分 `norms/core/AGENTS-test.md`（分层与对象定义 → core；计划 / 过程 / 报告流程 → flow）与 `norms/core/AGENTS-docs.md`（文档类型与落点 → core；三件套与报告路径 → flow）。
- [x] 3.3 其余 `norms/AGENTS-*.md` 按 D8 归位：`AGENTS-writing` / `AGENTS-project` / `AGENTS-skill` / `AGENTS-glossary` / `AGENTS-article` / `AGENTS-notebook` / `AGENTS-feishu` → `norms/core/`；`AGENTS-openspec` / `AGENTS-deploy` / `AGENTS-priority` → `norms/flow/`；`agents-defaults.yaml` → `norms/defaults/`；`retired-names.yaml` → `norms/core/`。
- [x] 3.4 写一次性迁移脚本：重写全仓 `norms/AGENTS-<x>.md` 引用（仓库根相对与 `../norms/` 两种形态），并生成「旧 § → 新文件 + §」映射表落 `notes/norm-section-map.md`（迁移期临时件，收尾后按迭代归档）。
- [x] 3.5 验收：`check_norms.py` 的 `resolve_ref` 全仓可达（rc=0）；旧路径 `norms/AGENTS-*.md` 直接子文件 0 个；映射表覆盖拆分文件的每个旧 §。

## 4. 流程层去重

- [x] 4.1 `readiness-standards.md` 3 → 1：正文落 `norms/flow/readiness-standards.md`（以 `and-env-diagnose` 版为基线）；`and-env-fix` / `and-env-warm` 的 `references/` 只留差异与调用点薄文件，指针回共享标准。
- [x] 4.2 `inspection-standards.md` 2 → 1：按本职拆回 `norms/flow/governance-standards.md`（看管）与 `norms/flow/discard-standards.md`（废弃）；两份 inspect skill 的 references 只留入口差异；标题回正为对应 skill。
- [x] 4.3 验收：同标准正文唯一（三份 readiness 正文哈希一致只保留一处；inspect 两份标题与所属 skill 一致）；`check_skill_contracts.py` rc=0；相关 SKILL.md「标准驱动」章的指针指向新位置且可达。

## 5. 默认值分发

- [x] 5.1 `cli/src/opencode.ts` 的 `deployBusinessNorms` 泛化为默认值分发（目录列表可配置，business 与 `code-*.md` 共用同一链路）；行为与现 business 链路等价。
- [x] 5.2 `cli/templates/norms/` 增默认值模板目录；`and init` / `and update` 复制与哈希基线逻辑复用现有实现。
- [x] 5.3 `.andops-norms.json` 入库口径写入 `cli/README.md` 与默认值 README（[必须] 入库；不入库时新克隆会把全部默认值判 `blocked`）。
- [x] 5.4 回归：`cli` 测试全绿；补「基线丢失（`{}`）→ 全部 `blocked`」用例与「未改 → 刷新」用例。

## 6. 复审与收口

- [x] 6.1 四套 checker 全绿：`check_norms.py`、`check_skill_contracts.py`、`check_core_snapshot.py`、`check_docs.py`。
- [x] 6.2 全仓引用可达性复核：`norms/` 新路径 118 处旧引用 0 残留；`skills/_shared/references/` 快照与权威哈希一致。
- [ ] 6.3 迭代页脚 `**change 清单**` 与三件套（`requirements.md` / `design.md` / `test-plan.md`）由准出阶段补；本 change 只负责实现面。
- [ ] 6.4 归档时由 `and-feature-admit` 关闭 D-33，关闭依据写本 change + 根 §二 四层表锚（[禁止] 两侧各留一套判据）。
