# Proposal：align-skill-norm-pointer

## Why

规范体系的引用白名单早已声明「skills → norms：指针消费，[禁止] 复述规范正文」（项目 `openspec/config.yaml` context），但执行面从未跟上：13 个 and-* skill 共 981 条模态句仅 145 处规范指针；实测 4 处漂移**全部落在纪律头最完备的两个文件**（qualify `verify-standards.md` 43 指针、admit `integration-standards.md` 27 指针）——纪律头写了「[禁止]复述」，却没有机器检查正文是否真的复述，`check_norms.py` 只查 norms 内部，skill↔norms 边界是守卫盲区。规范改了，skill 里的复述旧文不动，行为漂移随之发生。现在做，是因为漂移已经实际出现（不是理论风险），且本轮探索已把全量分类账摸清，改写范围与工作量可精确圈定。

## What Changes

- **L1 纪律统一（全 skill 轻量）**：13 个 and-* skill + `_shared` 共 14 个 references 文件统一「唯一权威声明 + 引用基准 + 禁复述边界 + 规范指针」纪律头；活读档 4 个文件（article-validate / design-audit / implementation-audit / upstream-audit）只补轻量头（引用基准 + 相关文件），不强制改结构。
- **L2 集中迁移（2 个文件实质改写）**：`verify-standards.md` 与 `integration-standards.md` 中与 norms 权威源重叠的判据复述迁出——机械面迁 `_shared` 引擎，语义面改规范指针（`AGENTS-x §y`）；顺修已测 4 处漂移与 admit `SKILL.md` description 误述。
- **L3 守卫（全 skill 纳管）**：`skills/_shared/tests/check_norms.py` 扩展三检查——①纪律四件套完整性（全 skill standards 文件）；②复述回潮（norms 判据关键词在 skill 文件中只允许出现在指针句，grep 可判代理）；③指针链健康（skill 引用的 `AGENTS-x.md §y` 文件与锚点可达性）。
- **规范解析器**：`skills/_shared/` 新增 norms 解析器（解析顺序：项目本地 `norms/` → 根 `AGENTS.md` 的 `andops:pointer` → 规范文件），不可达 fail-closed 报错，禁止静默降级。skill 运行时语义判定经解析器活读规范。
- **宪法触点 2 处**：`norms/AGENTS-skill.md` §四「references/ 承载本 skill 的规则正文」改写为「references/ 承载操作面与 skill 私有标准（作者集判定随包），规范规则正文一律指针/活读引用」；根 `AGENTS.md` 「私有执行标准…均随 skill 分发」口子注记同步收敛。
- 无 **BREAKING**：skill 对外行为契约不变，改的是规则正文存放位置与解析方式。

## Capabilities

### New Capabilities

（无——本仓按宪法 §六.9 不设能力 spec，本 change 声明 `skip_specs: true`。）

### Modified Capabilities

（无——行为契约不变，属规则正文位置迁移 + 工具守卫扩展，无 spec 级行为变化。）

## Impact

- `skills/and-feature-qualify/references/verify-standards.md`、`skills/and-feature-admit/references/integration-standards.md`（实质改写）；`skills/and-feature-admit/SKILL.md`（description 修正）
- 12 个 and-* skill 的 references 文件轻量补头；`skills/_shared/references/` 6 个契约文档轻量补头
- `norms/AGENTS-skill.md` §四、根 `AGENTS.md` 口子注记（宪法触点）
- `skills/_shared/tests/check_norms.py` 及其测试、新增 `_shared` 规范解析器模块
- 不动：分发契约（远引链已可用）、9 个 openspec-* skill（规则源是 openspec schema，不吃 norms）、`worktree_merge_check.py`（引擎已闭环）、活读档文件的结构
- 下游目标项目无感知：skill 副本经 `and update` 分发，norms 经 AGENTS.md 指针远引，链路已实测可达
