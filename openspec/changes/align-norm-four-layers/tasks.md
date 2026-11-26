# Tasks

## 1. 模型成文（单一权威）

- [x] 1.1 重写根 `AGENTS.md` §2.1 / §2.2 为一张六列表（层 / 主体 / 定义与判据 / 偏离权 / 基址 / 加载条件），四层为 `core` / `flow` / `team` / `project`；验证：表内恰 4 层、六列齐全，`norms/` 下每个文件在表中出现且仅出现一次（与目录比对脚本输出 0 差）
- [x] 1.2 改写 `norms/core/norm-ownership-contract.md` §一：删除三类表，改为指针（层归属见根 `AGENTS.md` §二）+ 保留分发语义；§三 优先级改写为「偏离权 + 同主题冲突即配置错误」；验证：契约内不再出现 `business 约定` 三类表，两个 `>` 公式 0 命中
- [x] 1.3 契约 §二 分发算法改为指针 `cli/README.md`，§五 删除不存在的 `check_business_norms.py` 行；验证：`grep check_business_norms` 全仓 0 命中，§二 含 `cli/README.md` 指针
- [x] 1.4 逐文件重写归属行（`> 归属：**核心层/流程层/团队层/项目层**`）与加载条件表述，覆盖 core / flow / team 全部 `AGENTS-*.md`；验证：脚本比对「文件归属行 ↔ §二 层列」0 差异
- [x] 1.5 重生成核心层快照（契约正文改动后）；验证：`python skills/_shared/tests/check_core_snapshot.py` 退出 0

## 2. 归位与搬家

- [x] 2.1 建 `norms/team/`，`git mv` 迁入 `AGENTS-code.md` / `AGENTS-article.md` / `AGENTS-notebook.md` / `AGENTS-feishu.md` 与 `norms/business/` 3 份、`norms/defaults/` 6 份语言规范；验证：`norms/business/` 与 `norms/defaults/` 目录不存在，`norms/team/` 含 13 份规范 + README
- [x] 2.2 `norms/defaults/agents-defaults.yaml` 移至 `norms/agents-defaults.yaml`；验证：全仓对旧路径引用 0 命中，`declaration_root.py` 取 `hosts` 段仍成功
- [x] 2.3 `code-*.md` 统一命名为 `AGENTS-code-<lang>.md`（含 `code-spring-cloud`）；验证：旧名引用 0 命中，模板源同名文件齐备
- [x] 2.4 合并 `norms/business/README.md` 与 `norms/defaults/README.md` 为 `norms/team/README.md`（成员表 + 归属 + 可改口径）；验证：README 成员表与目录实有文件逐行一致
- [x] 2.5 同步模板源 `cli/templates/norms/team/`（集合改名与文件改名）；验证：模板源与 `norms/team/` 内容同源可追溯，`and init --dry-run`（或试装）输出集名为 `team`

## 3. 送达改造（决策 A）

- [x] 3.1 `cli/templates/AGENTS.md.template` 增 team 指针（`{{ANDOPS_REPO}}/norms/team/`）与 project 指针（`./norms/project/`）；验证：渲染样例含两段指针，且 `classifyAgents` 对旧样例判 `refresh`、对新样例判 `noop`
- [x] 3.2 CLI 退役 `DEFAULT_NORM_SETS` / `deployDefaultNorms` / `.andops-norms.json` 写入；`--force-norms` 改为接受但空操作并提示已退役；验证：`cli` 单测更新后全绿，`--force-norms` 不再产生写入
- [x] 3.3 `and init` 脚手架 `<项目>/norms/project/`（空目录 + README 说明「项目特例写法」）；验证：新项目 init 后该目录与 README 存在，`and update` 对其 0 写入
- [x] 3.4 `and update` 新增存量迁移：按 `.andops-norms.json` 判定已改 / 未改，已改 `git mv` 至 `norms/project/` 并改标项目特例、未改删除、判不了即保留记因；支持 `--dry-run`；验证：夹具项目（旧布局 + 已改文件）迁移后文件落点正确、报告含逐项清单，重跑幂等
- [x] 3.5 重写 `cli/README.md` 分发章节（指针送达、无复制、参数表更新）；验证：章节内「复制 / 基线 / `--force-norms` 覆盖」旧语义 0 命中，`--help` 文本与 README 一致

## 4. 引用、旧名与机械面

- [x] 4.1 全部 norms 文件头部新增 `> 类型：规范正文 / 契约 / 标准 / 取值` 行（每份恰一行，值属闭集）；验证：脚本统计每份行数 = 1、值在闭集内
- [x] 4.2 `check_norms.py` 选区由 `AGENTS-*.md` 前缀改为「`norms/**/*.md` ∩ 类型元数据」；验证：脚本对全量 norms 文件运行，误报修至 `errors=0`
- [x] 4.3 `check_norms.py` 层归属检查改为「按基址声明 + 存在性」：core/flow/team 按仓库路径、project 按项目基址（缺目录记 `N/A（项目未建）`）；验证：人为删一份 team 文件的 §二 行 → 报红；project 基址缺失 → 不报红
- [x] 4.4 修复 17 处跨层悬空引用，并补 `classify-contract.md` / `gate-contract.md` 缺失元数据；验证：引用可达断言 0 错，`check_norms` 元数据检查 0 错
- [x] 4.5 16 处旧层名（触发层 / 横切层 / 程序项目层 / 文档项目层）改写为加载条件表述；验证：全仓 grep 四词 0 命中（`dev-notes/` 与 `openspec/changes/archive/` 历史除外）
- [x] 4.6 新增 `> 类型：` 后重跑 `check_core_snapshot.py` 与 `check_skill_contracts.py`；验证：两脚本退出 0

## 5. 文档与规范地图

- [x] 5.1 重写 `docs/reference/contracts/norm-ownership.md`（四层 / 基址 / 偏离权 / 分发 / 组合根 / 权威指 `norms/core/`）；验证：文档内 `business` / `默认值层` / 副本哈希 / 两条 `>` 公式 0 命中
- [x] 5.2 重写 `docs/technical/norm-ownership/README.md`（技术投影，权威指向 `norms/core/norm-ownership-contract.md`）；验证：快照目录不再被称权威
- [x] 5.3 改写 `docs/user-guide/project-owner.md`：四层表述、team 指针、**新增「项目特例写在哪、怎么声明」一节**、删副本/blocked 段；验证：新项目读者按文操作可定位 `norms/project/` 与声明面
- [x] 5.4 改写 `docs/reference/objects.md` 分发边界（S5 / L19 / L80）：去掉 `--force-norms` 覆盖语义与 business 副本；验证：对象登记表与 CLI 实际行为一致
- [x] 5.5 微调 `docs/architecture/system-model.md` ×2、`docs/architecture/compatibility.md`（含新增一条破坏性变更说明与迁移口径）、`docs/reference/contracts/README.md`（7 行权威路径 + §3 口径）、`docs/architecture/technology.md`；验证：四层名与权威路径全对，`架构扩展层` 术语未被误改
- [x] 5.6 新增 `docs/reference/norm-map.md`（定位 / 四层基址 / 主题清单 / 契约族 19 份 / 缺口与规划 / 阅读路径 / 维护纪律）；验证：19 份契约逐份有行，主题清单覆盖 core/flow/team 全部规范文件
- [x] 5.7 新增 `skills/_shared/tests/check_norm_map.py`（`norm-map` ↔ §二 ↔ 目录三方对拍）并接入收口套件；验证：删地图一行 → 报红；层标签写错 → 报红；全量时退出 0
- [x] 5.8 `docs/README.md` 三处登记（类型分组表 / 目录树 / 状态表）+ 参考路径更新，各改文档页脚版本与日期；验证：`python skills/_shared/tests/check_docs.py` 退出 0

## 6. 复审（集成）

- [x] 6.1 跑全套：`check_norms.py` / `check_core_snapshot.py` / `check_skill_contracts.py` / `check_docs.py` / `check_norm_map.py`；验证：全部退出 0
- [x] 6.2 `openspec validate --change align-norm-four-layers`；验证：退出 0（`skip_specs` 生效、无零 delta 报错）
- [x] 6.3 目标项目迁移演练（夹具或真实下游项目）：旧布局 → `and update --dry-run` → 实跑 → 复验指针与落点；验证：迁移清单逐项落地，重跑幂等
- [x] 6.4 收口断言汇总：6 份归属冲突归零、17 处断链归零、16 处旧层名归零、2 份缺元数据归零、1 个幽灵脚本归零；验证：`dev-notes/` 报告记录五项计数均为 0

## Workflow follow-up

- 准入阶段由 `and-feature-admit` 归档本 change 并回写台账（如涉及 D-3x 条目）。
- 复审后如需登记残余风险（team 跨机不可读、flow 扩充机制），走台账登记而非本 change 扩面。
