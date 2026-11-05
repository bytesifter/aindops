# 迭代需求:align-skill-norm-pointer

> 本迭代为 skill↔norms 边界补上**执行纪律与机器守卫**:引用白名单早已声明「skills → norms:指针消费,[禁止] 复述规范正文」,但 13 个 and-* skill 共 981 条模态句仅 145 处规范指针,且实测 4 处漂移全部落在纪律头最完备的文件上——缺的不是条款,是守卫与迁移。现状证据见 change `align-skill-norm-pointer` 的 proposal.md(Why)。
> 本文件是**迭代层需求文档(权威)**(`norms/AGENTS-docs.md` §1.8);openspec change `align-skill-norm-pointer` 引用本文档。
> 最后更新:2026-11-05

## 一、需求清单

| # | 需求 | 优先级 | 判据摘要 |
|---|------|--------|----------|
| R-1 | 纪律头统一(全 skill 纳管) | 高 | 13 个 and-* skill + `_shared` 共 14 个 standards/references 文件按档位补齐:完整档 / 契约档查四件套(唯一权威声明 + 引用基准 + 禁复述边界 + 规范指针),活读档只补轻量头(引用基准 + 相关文件),[禁止] 改活读档正文结构 |
| R-2 | 判据复述集中迁移 | 高 | `verify-standards.md` / `integration-standards.md` 与 norms 重叠的判据复述迁出——机械面迁 `_shared` 引擎、语义面改规范指针;已测 4 处漂移以 norms 为准绳逐条修正,[禁止] 反向改 norms 迁就 skill 现状 |
| R-3 | 复述回潮有机器守卫 | 高 | norms 判据关键词在 skill 文件中出现时同行 [必须] 同现规范指针句;守卫可对存量全 skill 跑出复述点清单并清零 |
| R-4 | 指针链断链 fail-closed | 高 | skill 引用的 `AGENTS-x.md §y` 文件与锚点可达性有守卫;解析不可达 [必须] 报错停,[禁止] 以「skill 自带旧文」静默兜底 |
| R-5 | 规范解析器(L3 基座) | 高 | 三步解析顺序(项目本地 norms/ → 根 `AGENTS.md` 的 `andops:pointer` → 规范文件),支持文件与 `#§锚` 两种参数;供守卫与 skill 运行时语义判定复用 |
| R-6 | 宪法触点措辞收敛 | 中 | `norms/AGENTS-skill.md` §四 references 定位改写(操作面 + 私有标准随包 + 规范正文一律指针/活读)与根 `AGENTS.md` 口子注记互恰,无强度不一的重复规则 |
| R-7 | 目标项目实测可达 | 中 | 在一个目标项目根上,解析器返回正确规范文件路径(远引链两跳可达) |

## 二、判据摘要(可判定性自检)

1. 纪律头缺失 → 守卫四件套 / 轻量头检查报红(拒绝得了「无头文件」)
2. 复述回潮 → 关键词行无指针句即报红(拒绝得了「改了规范 skill 不跟」)
3. 指针悬空 → 解析器 `NormUnreachableError` + 守卫健康检查报红(拒绝得了「静默用旧规则」)
4. 违反 A 纪律新写 skill 正文复述 → 收口套件拦截(拒绝得了「落地即违约」)

## 三、非目标

- 不动分发契约(norms 不随包——远引链实测可达)
- 不改 9 个 openspec-* skill(规则源是 openspec schema,不吃 norms)
- 不动 `worktree_merge_check.py`(Change B 另行扩展)
- 不清理 skill 私有标准(作者集判定合法随包,宪法 §六.8 Q1)
- 无 BREAKING:skill 对外行为契约不变,改的是规则正文存放位置与解析方式

## 四、引用关系

- 技术方案:`dev-notes/proposals/align-skill-norm-pointer/README.md`(决策摘要,沉淀 change design D1-D6);测试计划:`dev-notes/test-plans/align-skill-norm-pointer/README.md`(层表态与场景矩阵)。
- openspec change `align-skill-norm-pointer` 的 proposal.md / design.md / tasks.md 引用本文档。
- 宪法与归属判据:`AGENTS.md` §六.8、`norms/AGENTS-skill.md` §四。
