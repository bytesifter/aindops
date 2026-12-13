# 复核表：refresh-doc-footer-freshness（29 篇页脚补刷逐篇复核）

> change：`refresh-doc-footer-freshness`（台账 F-205 件1）｜实施：2026-12-13｜执行：apply-footer-refresh（apply 代理）
>
> **判据（语义权威引用，件2 `pin-doc-footer-semantics` 产出）**：根 `AGENTS.md` §六.2——「最后更新」= 最后实质修订（内容行变更之日；纯格式 / 锚点 / 链接修正 / 元数据自身更新不算实质修订）；同源对齐见 `norms/core/AGENTS-docs.md` §1.4（「最后更新」取实质修订日，「版本」取其所属发布）。
>
> **核实方式**：逐篇 `git log --follow --format='%cs|%h|%s'` 自新向旧核对，逐笔 `git show <sha> -- <file>` 核 diff 内容判定实质 / 排除；排除闭集 = 纯格式（BOM / 排版）/ 锚点（上游锚行维护）/ 链接修正（权威基址变更）/ 元数据自身（页脚行与版本行校正）。
>
> **版本映射（design D3，对照 `docs/architecture/compatibility.md` §7）**：实质修订提交日 > 2026-11-17 → 1.3.0。本批 34 篇实质修订日 ∈ {2026-11-22 … 2026-12-12}，全部落于 1.3.0 段；34 篇版本行现值全部已为 1.3.0 → 版本行逐篇复核后零改动。
>
> **快照基线**：`footer-freshness-snapshot-before.json`（scanned=34 / findings=29）；**复跑**：`footer-freshness-snapshot-after.json`（scanned=34 / findings=6，残差逐条归因见 §三）。

## 一、逐篇复核表（34 篇 = 29 候选 + 5 快照外）

> 列说明：「排除的后置提交」= 实质修订之后触及该文件、按判据排除的提交（造成机械面 last_commit 晚于实质修订日）；「判定」= 新页脚是否等于最后实质修订日。

| # | 文件 | 原页脚 | 最后实质修订（SHA+日期） | 排除的后置提交 | 新页脚 | 版本行 | 判定 |
|---|---|---|---|---|---|---|---|
| 1 | docs/technical/assessment/README.md | 2026-11-22 | fbcbeb73 / 2026-12-09（新增「决策摘要」节） | 无 | **2026-12-09** | 1.3.0（原值合规） | ✅ 刷新，差值归零 |
| 2 | docs/technical/mode-system/README.md | 2026-11-22 | fbcbeb73 / 2026-12-09（「决策摘要」） | 无 | **2026-12-09** | 1.3.0 | ✅ 刷新，差值归零 |
| 3 | docs/technical/norm-ownership/README.md | 2026-12-10 | fbcbeb73 / 2026-12-09（「决策摘要」） | ab7a5869（12-10 上游锚行维护）/ 26cf948e（12-10 BOM 清理） | **2026-12-09**（改提前，D2） | 1.3.0 | ✅ 刷新，差值归零（快照外假阴性，见 §四） |
| 4 | docs/technical/report-renderer/README.md | 2026-11-22 | fbcbeb73 / 2026-12-09（「决策摘要」） | 无 | **2026-12-09** | 1.3.0 | ✅ 刷新，差值归零 |
| 5 | docs/technical/shared-engine/README.md | 2026-12-10 | fbcbeb73 / 2026-12-09（「决策摘要」） | ab7a5869（12-10 锚行）/ 26cf948e（12-10 BOM） | **2026-12-09**（改提前，D2） | 1.3.0 | ✅ 刷新，差值归零（快照外假阴性，见 §四） |
| 6 | docs/getting-started/installation.md | 2026-11-30 | eb5dec1f / 2026-12-10（示例路径去个人化 2 行正文） | 无（同提交版本行 1.1.0→1.3.0 属元数据分句，不改变实质日） | **2026-12-10** | 1.3.0 | ✅ 刷新，差值归零 |
| 7 | docs/getting-started/quick-start.md | 2026-11-20 | eb5dec1f / 2026-12-10（示例路径 1 行） | 无 | **2026-12-10** | 1.3.0 | ✅ 刷新，差值归零 |
| 8 | docs/architecture/README.md | 2026-11-29 | 9a20b2df / 2026-11-30（AndOps→AINDops 更名） | 无 | **2026-11-30** | 1.3.0 | ✅ 刷新，差值归零 |
| 9 | docs/architecture/system-model.md | 2026-12-10 | 33325dff / 2026-12-11（审计传感器 4 表行） | 无 | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |
| 10 | docs/architecture/technology.md | 2026-11-20 | 33325dff / 2026-12-11（checker 调用名 1 行） | 无 | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |
| 11 | docs/architecture/data-model.md | 2026-11-29 | f3974857 / 2026-11-30（aind CLI 更名；同日 9a20b2df 亦实质） | 无 | **2026-11-30** | 1.3.0 | ✅ 刷新，差值归零 |
| 12 | docs/architecture/deployment.md | 2026-11-20 | f3974857 / 2026-11-30（aind 更名；同日 9a20b2df 亦实质） | 无 | **2026-11-30** | 1.3.0 | ✅ 刷新，差值归零 |
| 13 | docs/user-guide/maintainer.md | 2026-11-22 | 9a20b2df / 2026-11-30（读者行更名） | 无 | **2026-11-30** | 1.3.0 | ✅ 刷新，差值归零 |
| 14 | docs/user-guide/operator.md | 2026-11-20 | 33325dff / 2026-12-11（传感器行） | 无 | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |
| 15 | docs/user-guide/project-owner.md | 2026-11-30 | 250ec2fe / 2026-11-30（旧名标注 2 行；同日 f3974857 大量实质更晚未出——f3974857 在 250ec2fe 之前） | eb5dec1f（12-10 仅版本行 2.2.0→1.3.0，元数据排除） | 2026-11-30（零改动） | 1.3.0 | ✅ 已合规免改（机械 delta 10 属形态 b） |
| 16 | docs/reference/loops.md | 2026-11-30 | 33325dff / 2026-12-11（传感器行 2 处） | 无 | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |
| 17 | docs/reference/mode-matrix.md | 2026-12-09 | 33325dff / 2026-12-11（审计 skill 9→2 清单收缩） | 5d66e268（12-09 BOM+页脚行）/ eb5dec1f（12-10 页脚行） | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |
| 18 | docs/reference/norm-map.md | 2026-12-12 | 5aee4c5a / 2026-12-12（缺陷词族表行 + 页脚同提交） | eb5dec1f（12-10 仅版本行，元数据排除） | 2026-12-12（零改动） | 1.3.0 | ✅ 已合规免刷（快照外，tasks 6.3 预排核对成立） |
| 19 | docs/reference/objects.md | 2026-12-09 | 33325dff / 2026-12-11（传感器行 2 处） | 无 | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |
| 20 | docs/reference/report-schemas.md | 2026-11-22 | 33325dff / 2026-12-11（audit 表行） | 无 | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |
| 21 | docs/reference/skill-map.md | 2026-12-09 | 33325dff / 2026-12-11（审计 skill 9→2 清单 4+/7-） | 5d66e268（12-09 BOM+页脚行）/ eb5dec1f（12-10 页脚行） | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |
| 22 | docs/reference/contracts/README.md | 2026-11-30 | 9a20b2df / 2026-11-30（读者行更名） | eb5dec1f（12-10 仅页脚两行校正，排除） | 2026-11-30（零改动） | 1.3.0 | ✅ 已合规免改（机械 delta 10 属形态 b） |
| 23 | docs/reference/contracts/declaration.md | 2026-11-22 | 9a20b2df / 2026-11-30（声明文件名 2 表行） | 无 | **2026-11-30** | 1.3.0 | ✅ 刷新，差值归零 |
| 24 | docs/reference/contracts/evidence.md | 2026-11-22 | 33325dff / 2026-12-11（传感器行） | 无 | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |
| 25 | docs/reference/contracts/ledger.md | 2026-11-22 | f3974857 / 2026-11-30（派发动作 aind 更名） | 无 | **2026-11-30** | 1.3.0 | ✅ 刷新，差值归零 |
| 26 | docs/reference/contracts/lifecycle-object.md | 2026-11-22 | 8ae130a3 / 2026-11-22（建档全文） | c2827f45（11-26 权威基址 skills→norms 链接修正 2 行，排除） | 2026-11-22（零改动） | 1.3.0 | ✅ 已合规免改（机械 delta 4 属形态 b） |
| 27 | docs/reference/contracts/loop.md | 2026-11-22 | 9a20b2df / 2026-11-30（环表更名） | 无 | **2026-11-30** | 1.3.0 | ✅ 刷新，差值归零 |
| 28 | docs/reference/contracts/norm-ownership.md | 2026-11-30 | f3974857 / 2026-11-30（aind update 文案；同日 9a20b2df 亦实质） | eb5dec1f（12-10 仅页脚两行校正，排除） | 2026-11-30（零改动） | 1.3.0 | ✅ 已合规免改（机械 delta 10 属形态 b） |
| 29 | docs/reference/contracts/reclaim.md | 2026-11-22 | f3974857 / 2026-11-30（兜底 skill 更名） | 无 | **2026-11-30** | 1.3.0 | ✅ 刷新，差值归零 |
| 30 | docs/reference/contracts/report.md | 2026-11-22 | 33325dff / 2026-12-11（audit 表行） | 无 | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |
| 31 | docs/concepts/product-philosophy/README.md | 2026-12-10 | 8660c3b0 / 2026-12-10（命名口径实质 + 页脚同提交） | 26cf948e（12-10 BOM 同日，排除） | 2026-12-10（零改动） | 1.3.0 | ✅ 已合规免刷（快照外） |
| 32 | docs/architecture/compatibility.md | 2026-12-10 | b4d3c2b5 / 2026-12-10（宿主分类实质 2 行 + 页脚同提交） | 26cf948e（12-10 BOM 同日，排除） | 2026-12-10（零改动） | 1.3.0 | ✅ 已合规免刷（快照外） |
| 33 | docs/README.md | 2026-11-29 | 9a20b2df / 2026-11-30（更名 3 行） | 无 | **2026-11-30** | 1.3.0 | ✅ 刷新，差值归零 |
| 34 | docs/charter.md | 2026-12-10 | 33325dff / 2026-12-11（五环表 4 行） | 26cf948e（12-10 BOM）/ 8660c3b0（12-10 命名口径为前一实质） | **2026-12-11** | 1.3.0 | ✅ 刷新，差值归零 |

**验收主判据**：29 条快照候选 + 2 篇快照外改提前，全部满足「新页脚 = 最后实质修订日」，差值（页脚 vs 实质修订日）归零；免改 7 篇（#15/#18/#22/#26/#28/#31/#32）逐篇核实页脚已等于实质修订日。

## 二、刷新篇目汇总与差值分布（27 篇实际改动，diff 各仅「最后更新」1 行）

| 新页脚段 | 篇目 | 差值分布 |
|---|---|---|
| 2026-11-30（9 篇） | #8 arch/README、#11 data-model、#12 deployment、#13 maintainer、#23 declaration、#25 ledger、#27 loop、#29 reclaim、#33 docs/README | +1d ×3（11-29→11-30）、+8d ×4（11-22→11-30）、+10d ×2（11-20→11-30） |
| 2026-12-09（5 篇） | #1 assessment、#2 mode-system、#3 tech norm-ownership、#4 report-renderer、#5 tech shared-engine | +17d ×3（11-22→12-09）、−1d ×2（12-10→12-09 改提前，D2） |
| 2026-12-10（2 篇） | #6 installation、#7 quick-start | +18d、+20d |
| 2026-12-11（11 篇） | #9 system-model、#10 technology、#14 operator、#16 loops、#17 mode-matrix、#19 objects、#20 report-schemas、#21 skill-map、#24 evidence、#30 report、#34 charter | +1d ×2、+2d ×3、+11d ×1、+19d ×3、+21d ×2 |

版本行：34 篇复核全部已为 1.3.0 = D3 映射目标值，零改动（D3「刷新动作预期集中在最后更新行」成立）。

## 三、机械面对拍（tasks 10.2）：复跑残差逐条归因

复跑 `python skills/aind-project-audit/scripts/footer_freshness.py --root .`：scanned=34 / **findings=6**（基线 29）。**注意**：本刷新改动在工作区未提交（git 只读约束），last_commit 不含刷新提交——提交后（qualify 阶段）每篇将叠加形态 a 残差（delta = 补刷提交日 − 页脚日），D4 已预先声明，不视为未修复。当前 6 条残差全部属形态 b（实质修订之后的后置格式 / 锚点 / 链接 / 元数据提交），无两类之外残差：

| 残差篇目 | delta | 归因（形态 b：排除类后置提交） |
|---|---|---|
| docs/user-guide/project-owner.md | 10d | eb5dec1f（12-10）仅版本行校正——元数据排除，页脚 11-30 = 实质日正确 |
| docs/reference/contracts/README.md | 10d | eb5dec1f（12-10）仅页脚行校正——排除，页脚 11-30 = 实质日正确 |
| docs/reference/contracts/norm-ownership.md | 10d | eb5dec1f（12-10）仅页脚行校正——排除，页脚 11-30 = 实质日正确 |
| docs/reference/contracts/lifecycle-object.md | 4d | c2827f45（11-26）权威基址链接修正——排除，页脚 11-22 = 实质日正确 |
| docs/technical/norm-ownership/README.md | 1d | ab7a5869（12-10 锚行）+ 26cf948e（12-10 BOM）——排除，页脚已如实刷至实质日 12-09 |
| docs/technical/shared-engine/README.md | 1d | 同上（ab7a5869 + 26cf948e）——排除，页脚已如实刷至实质日 12-09 |

机械口径差如实记录（design D2）：footer_freshness.py 用 `git log -1`（无 --follow、不区分实质/格式提交），与裁决口径（实质修订日）不一致；上表 6 条在机械口径下出 finding、在裁决口径下页脚已合规——以裁决口径为准。

## 四、预排与快照差异（tasks 10.4）

- 预排 34 篇扫描面 vs 快照 29 候选：快照外 5 篇 = #3/#5（tech norm-ownership / tech shared-engine）、#18 norm-map、#31 product-philosophy README、#32 compatibility。
- **#3/#5 快照外但语义面不合规**（页脚 12-10 > 实质 12-09，机械 delta=0 属假阴性——最后提交 12-10 为排除类锚行/BOM 提交恰与页脚同日）：按 tasks 2.3/2.5 预排与 design D2「改提前」条款执行刷新，不记免刷。
- **#18/#31/#32 语义面完全合规**（页脚 = 实质日）：按 tasks 6.3/8.1/4.4 记「已合规，免刷」，零改动。
- 快照内 4 篇经核实页脚已 = 实质日（#15/#22/#26/#28）：免改，机械残差归因形态 b（见 §三）。
- 无「快照新增候选」——快照 29 条与预排候选集的差集即上述两类，全部处置落档。

## 五、格式面回归（tasks 10.3）

```
$ python skills/_shared/tests/check_docs.py .
[docs] OK
check_docs rc=0
```

## 六、触碰面声明

- 本 change diff = 27 篇 docs 页脚「最后更新」行（各 1 行）+ 2 份机械快照 JSON（本目录）+ 本复核表 + tasks 勾选；版本行零改动。
- 不改 norms / skills / checker / 台账；footer_freshness.py 口径问题如实记录于 §三，修订归后续 change。
