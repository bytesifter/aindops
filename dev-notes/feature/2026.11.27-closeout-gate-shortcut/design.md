# 迭代技术方案：closeout-gate-shortcut

- 分支：feature/closeout-gate-shortcut
- 批次：2026.11.27

## 背景与约束

- 门禁引擎 `skills/_shared/worktree_merge_check.py` 原以硬编码 `PURE_DOC_WHITELIST = ("docs/", "articles/", "dev-notes/")` 判纯文档豁免，与 T2 排除面、纯文档白名单三处口径并存。
- `gate-rubric.md` / `evidence-contract.md` / `verify-standards.md` 等门禁规则文件集由 `BOOTSTRAP_RULE_FILES` 声明：本迭代三条 change 全触碰其中文件，各自为 **gate-changing change**，须 bootstrap 双指纹留痕 + 合并后 master 侧复核。
- 告警（F-173）：引擎默认值读取曾按模块位置 `parents[2]` 推仓根，分发副本会解析到 `.dsh/` 并回落兜底；本迭代不得复用该取根方式。
- 约束：判定器自校验要求「文件 ≡ HEAD blob」，故判定器改动必须先提交再判定。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 程序面路径集落 `norms/agents-defaults.yaml` 的 `gate.paths`（`program` / `non_program`），引擎 `load_gate_paths()` 读取，**未登记路径一律视为程序面** | 符合 §六.5 取值面分离；fail-closed 默认让「漏登记」永远朝安全侧倒（最坏多跑一轮） | 从 `deploy/project.yaml` 的 `test_units` 推导 —— 否决：`test_units` 是测试计量单位，不是路径分类权威 |
| D2 | `program_surface` 四态：`program` / `non_program` / `ambiguous` / `undetermined`；仅 `non_program` 可短路，行为载体（程序面内 `.md`）交 AI 复核、判不清即全跑 | 引擎不判语义，只做机械归类；把「判不清」显式建模，避免沉默放行 | 三态（省掉 `ambiguous`）—— 否决：会把 `.md` 措辞改动直接判成程序面，D-16 的收益全丢 |
| D3 | 纯文档豁免复核改为读声明面的 `non_program`，即三套判据收敛为一张声明 | 消除三处口径并存，纯文档豁免降为子集判定 | 保留独立 `pure_doc` 名单 —— 否决：两份名单必然漂移 |
| D4 | T2 单分支轮短路取 **A（`covered-by-qualify`）**：合并对象数 = 1 ∧ diff ⊆ 非被测面 ∧ 两侧指纹相等 | 指纹相等即 T2 重测的树与准出时字节等价，重测无新信息；复用 D5 的等式原语 | B（冒烟降级：只跑 `up` + e2e）—— 否决：只多跑 `up`，信息量近乎零，还要另定「降到哪几层」的判据 |
| D5 | 三件套内容指纹：qualify 报告 `triad_fingerprint` 节留痕三文件 sha256，admit 对拍相等记 `inherited`、不等全判 | 给「未变更」一个可对账的机械依据，取代每轮全量 AI 复判 | 只记 `git rev-parse HEAD` —— 否决：commit 变化频繁，且三件套改动常与代码同提交，绑 commit 无法表达「三件套未变」 |
| D6 | 入口资格三结局 `eligible` / `evidence-refresh` / `no-closeout-object`；**不可判一律 `eligible`** | 宁可多走一轮闭环，不可漏收口；三结局均为一等结局而非豁免 | 二元「有 / 无对象」—— 否决：无法区分「只剩证据补课」这一中间态，会逼出无谓全层重取证 |
| D7 | 散落件判定**复用** `check_stray_files.py` 的 `collect_stray_files()`，引擎只消费；执行腿只管阻断、不删除 | 判据只此一份，避免与 §5.2 正文漂移；检测默认开启的前提是不涉删除授权 | 引擎内重写「多余内容」分类 —— 否决：两份判据必然分叉（F-179 教训）。**本轮一阶为 advisory（进 `notes`）**：直接进 `reasons` 会让测试夹具的合法未跟踪件全线误拦，阻断形态待「准出前提交面闭合」前提成立后启用 |
| D8 | 顺序不变量：资格判定 → 改动性质判定 → 短路 / 全跑 | 资格不成立时判改动性质会产出「既不该收口、又判了短路」的矛盾记录 | 并行两判 —— 否决：同上 |
| D9 | 本迭代三条 change 各自走 bootstrap：按分支口径判一次 + 双指纹留痕 + 合并后 master 侧复核 | 判定器改判定器存在口径自指，bootstrap 只解锁自指、不豁免层证据 | 合并后单次判 —— 否决：分支口径与 master 口径的指纹不同，缺一侧无法复核 |

## 关键取舍

- **短路强度 vs 误判代价**：所有短路都以「机械等式」为条件（指纹相等 / diff 子集），并把不可判态显式记为回退信号；代价是保守路径仍会多跑（例如 `ambiguous` 一律全跑）。
- **散落件阻断延后一阶**：换来的是不误伤测试夹具，代价是 §5.2 的事前拦截本轮只到「可见」而非「阻断」；该缺口已进实施发现清单。
- **单分支含代码仍短路**：接受「T2 对同指纹树的重测无信息」这一前提，代价是靠 D3 的 `git 还原 + 补跑` 兜底。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
