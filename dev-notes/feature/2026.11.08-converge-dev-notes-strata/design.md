# 迭代技术方案：converge-dev-notes-strata

- 分支：feature/converge-dev-notes-strata
- 批次：2026.11.08
- 落地契约：`../../openspec/changes/converge-dev-notes-strata/design.md`（全文唯一权威，本文件为判据摘要）

## 背景与约束

- 现状：`dev-notes/` 史前 `archive/` 存档 + 顶层平铺三树（proposals / requirements / test-plans）+ `test-reports/master/`（master 侧集成验证证据直落根）——与 §1.8 迭代制目标形态冲突；历史迭代边界散落、无身份锚
- 约束：历史文档快照纪律（[禁止] 回改内容）；`openspec/` 归档零触碰；G3 引擎判定逻辑零改动（D5）；Windows 超长路径（仓库 `core.longpaths true`）；master 第一父链 94 merge 是唯一可信迭代边界拓扑
- 判定事实：`code_fingerprint` 绑 `git ls-tree HEAD`（提交树而非工作树）——守恒核对与指纹验证均以提交树为准

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 档案袋证据平铺：`evidence_root()` 输出 EV_ROOT + EV_LATEST 两行，消费点统一 `${EV_ROOT}/${EV_LATEST}/...`；runs 始终 `${EV_ROOT}/runs/` | 平铺一次成型无 `latest/` 二次跳转，治理档案袋自证 | 否决保留 latest/ 指针层：双路径并集已兼容但语义冗余，指针层是历史包袱 |
| D2 | master 集成验证证据 → `dev-notes/governance/<ts>/evidence/`，`test-reports/master/` 概念消灭 | master 非执行单元，集成证据归属治理档案袋；7aefc12 既有证据原样保留随报告记账 | 否决继续落 test-reports/master/：与「回落收容 = 非迭代执行单元」语义冲突 |
| D3 | `test-reports/` 缩编回落收容（契约沙箱 / 违规直跑 / 散装手动验证；批次只能人建） | 收容是兜底不是证据通道，多义落点稀释 G3 寻址确定性 | 否决保留旧多义语义：证据落点多义会破坏指纹寻址的可复核性 |
| D4 | 归位单位 = 迭代：git 第一父链拓扑还原（merge diff 新增文件 → 该 merge 即迭代边界） | merge 是唯一客观迭代边界；openspec 归档零触碰 | 否决按 change 归组：change 与迭代多对一，还原不可靠 |
| D5 | G3 引擎零改动（核对确认制），仅 docstring 过时示例文本适配 | 双路径并集 / `_feature_label` / `FINGERPRINT_EXCLUDES` 迁移后语义自然；`legacy/` 计入指纹树是正确语义 | 否决顺手重构引擎：扩大回归面，违背最小改动纪律 |
| D6 | `archive/` 条目删除 + 无主文档处置规则入 `dev-notes/README.md` §四 | archive/ 是史前快照，迭代制下无存活语义 | 否决保留 archive/ 作冷存档：与迭代制双轨并存制造第二真实源 |
| D7 | 历史迭代目录 `<merge日期>-<feat_dir>/` + README 身份锚 + `legacy/<树名>/<change名>/` | 连字符形态天然不被 `resolve_iteration` 命中（目录级自证），身份锚可复核 | 否决点分日期形态：可被门禁解析误命中当期迭代（6.4 前置核查实证，20 键已纠偏并入连字符目录） |
| D8 | 考古机械化：201 键映射（181 机器认领 + 20 三源法）+ 92 runs 时间戳窗口对齐 | 人肉归组不可复核；三源法判定链可留痕（owner-gate 按证据主体提交链归位） | 否决纯人工判定：无判定表即无守恒与复核基础 |
| D9 | 纯搬移纪律：`git mv` + 前后守恒核对（文件数 / 字节数 / git status 三层） | rename 检测 + 字节守恒是零改动的机械证明 | 否决复制 + 删除：丢 rename 追溯链 |

## 关键取舍

- **ff 时代精度损失**：无 merge 提交的迭代边界以首个触碰文件还原，README 身份锚声明近似性，不冒充精确边界
- **对不上者兜底**：证据类进 `test-reports/` 回落收容并登记；文档类原位保留登记待考
- **规范与迁移分提交**：可独立回滚

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 下游 AndOps 项目（含 deploy/ 载体） | deploy/ 历史证据考古迁移按本迭代映射方法执行（迁移指引随 `and update` 分发） | 否 | 无（指引随分发，不立 change） |

**最后更新**：2026-11-08
