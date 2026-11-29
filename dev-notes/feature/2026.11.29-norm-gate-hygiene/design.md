# 迭代技术方案：norm-gate-hygiene

- 分支：feature/norm-gate-hygiene
- 批次：2026.11.29

## 背景与约束

- 本批四条台账项（F-108 / F-173 / F-123 / F-26）同迭代同树，`and-workitem-dispatch` 于 2026-11-29 锁定（台账提交 `97d6794c..ccd7e613`，已推 `origin/master`）；四条证据路径两两不撞，可同树串行实施。
- 本项目零工作负载：`openspec/config.yaml` 的 context 声明 deploy/ 空镜像清单、无应用入口；`deploy/project.yaml` 的 `test_units` 声明 `andops` / `cli` 两单位（unit 为义务层），无运行时对象可验。
- 分发面约束：`skills/_shared/` 的权威源 = 根 `skills/`，副本 `.dsh/skills/` 由 `local_copy_sync.py` 再生、`check_skill_copy_sync.py` 守卫；`norms/` 随 `and update` 分发到下游项目。
- 指纹口径已冻结：`norms/agents-defaults.yaml` 的 `fingerprint.excludes` 声明清单（含重复 `tasks.md`）算出 `aeba16f6acd1`，仓内 186 份存量证据使用该值。
- 版本形态的规范措辞尚未裁决：根 `AGENTS.md` §六.2 写「skill 文件为文件修订号（x.y）」，而现存合法值均为三段 `x.y.z`——该张力归台账 F-112，本迭代不裁决。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 行尾策略取 `* text=auto eol=lf` + 二进制后缀 `binary` 宏，不新增检查器 | 让入库与检出都由仓库表态；git 属性本身即执行机制 | 只写 `text=auto`（检出任本地 autocrlf 决定，问题留一半）；`eol=crlf`（目标机以 bash 面为主，LF 是硬要求）；再加 CRLF 扫描器（同一判据两份实现） |
| D2 | skill 版本形态取 `x.y.z` 严格断言 | 现存 6 份合法值均为三段；F-112 的拟立裁决亦为「frontmatter `x.y.z` 唯一锚」 | 只禁首点（留两段 / 四段缝）；按 §六.2 现文复位 `x.y`（丢补丁粒度，且与现值冲突） |
| D3 | 形态措辞张力承接 F-112，本批不改 §六.2 | §六.7 主题单一权威：版本格式分派只在根 `AGENTS.md` 一处维护，改它就是 F-112 的活 | 顺手改 §六.2（抢 F-112 裁决且无本批授权） |
| D4 | 取根收敛到单原语 `repo_root.resolve`（git 工作树边界 → marker 父链 → None），`_MODULE_ROOT` 降为最后兜底 | 消除同文件两份 + 跨文件第三份实现；git 给出工作树边界的权威答案 | 复制逻辑进 `declaration_root`（同判据三份实现，与 F-173 成因同型）；只用 git（无 git 的下游分发目录不可用） |
| D5 | 迁移记录取四类判据（常驻规则 / 约定后果 / 文件修订记录 / 一次性） | 二分口径会误伤版本记录段与下游现行指引；四类可逐句判 | 二分 + 白名单例外（名单随文件增减腐烂） |
| D6 | 历史迭代目录改「冻结形态」而非删类型 | 门禁仍需解析存量目录；类型可判定性必须与动作方法分开 | 删类型（门禁对存量目录 fail-closed）；保留原样（时点与方法继续被当规则读） |

## 关键取舍

- **存量检出保持现状**：`eol=lf` 只在下一次检出生效，本迭代不强制全树重检出；代价 = 旧 clone 需重新检出才转 LF，迁移说明落迭代证据件（`test-reports/consistency-report.md` §7）。
- **不改历史**：不重写已提交行尾，不回改 `openspec/changes/archive/` 与 `dev-notes/` 历史面。
- **不去重 `fingerprint.excludes`**：去重会改变 `fingerprint_scheme()`、使 186 份存量证据失配；该对象归 F-174，届时同步更新基线 `aeba16f6acd1`。
- **不改 §六.2 版本分派措辞**：F-112 承接；本迭代只落机械断言与取值复位，回调面收敛在 `check_skill_contracts.py` 的 `_VERSION_RE` 一处。
- **迁移记录清单落 change 工件附录**：不写 `docs/`，避免再造一份常驻「迁移史文档」。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 经 `and update` 的下游项目 | 无需改动：行尾策略不在分发面；norms 文本与 skill 版本形态属声明面更新，无契约变更 | 否 | 无 |

**最后更新**：2026-11-29
**版本**：0.1
