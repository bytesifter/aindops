# 迭代技术方案：converge-dev-notes-strata

- 分支：feature/converge-dev-notes-strata
- 批次：2026.11.08
- 落地契约：`../../openspec/changes/converge-dev-notes-strata/design.md`（全文唯一权威，本文件为判据摘要）

## 决策清单

- D1 档案袋证据平铺：`evidence_root()` 输出两行（EV_ROOT + EV_LATEST 段）；master 平铺时 EV_LATEST=`.`，消费点统一 `${EV_ROOT}/${EV_LATEST}/...`；runs 始终 `${EV_ROOT}/runs/`
- D2 master 集成验证证据 → `dev-notes/governance/<ts>/evidence/`；`test-reports/master/` 概念消灭（既有 7aefc12 证据原样保留不删改，随治理报告记账）
- D3 `test-reports/` 缩编回落收容（契约沙箱 / 违规直跑 / 散装手动验证；批次只能人建，[禁止] 借收容落迭代证据）
- D4 归位单位 = 迭代：git 第一父链拓扑还原（merge diff 新增文件 → 该 merge 即迭代边界），openspec 归档零触碰
- D5 G3 引擎零改动（核对确认制）：判定逻辑零改动，3 处 docstring 过时示例文本适配；`governance/` 不在 `_evidence_roots` 天然退出门禁扫描面；`legacy/` 计入指纹树是正确语义（历史文档是被测代码树一部分）
- D6 `archive/` 条目删除 + 无主文档处置规则入 `dev-notes/README.md` §四（优先考古归位，真无主开 change 定去处）；archive/ 目录本体随迁移执行拆除
- D7 历史迭代目录形态：`<merge日期>-<feat_dir>/` + README 身份锚（声明「考古还原，非当期产物」+ 原分支全 ref + merge 哈希 + 认领键清单 + 互引路径失效注记）+ `legacy/<树名>/<change名>/`（保留当时形态）+ `test-reports/`（证据重聚）
- D8 考古机械化：iter-map 方法扩为迁移映射脚本（一次性不入库，脚本与清单留痕本迭代 test-reports/）；20 未认领键三源法（A 提交定位 + 提交信息 change 名 + 名字精确匹配 openspec 归档）；92 runs 时间戳窗口 + admit 报告内层证据计数交叉验证
- D9 纯搬移纪律：`git mv` + 前后守恒核对（文件数 / 字节数 / git status 三层）

## 关键取舍

- **ff 时代精度损失**：无 merge 提交的迭代边界以首个触碰文件还原，README 身份锚声明近似性，不冒充精确边界
- **对不上者兜底**：证据类进 `test-reports/` 回落收容并登记；文档类原位保留登记待考
- **规范与迁移分提交**：可独立回滚

**最后更新**：2026-11-08
