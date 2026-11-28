# Tasks

## 1. 程序面路径集声明（先测后实现）

- [x] 1.1 `norms/agents-defaults.yaml` 增 `gate.paths` 段（`program` / `non_program` 两组前缀集），默认值按 design D1；`norms/core/AGENTS-test.md` 或 `norms/flow/` 相应标准以指针消费，[禁止] 在引擎内另存一份清单。验证：`python skills/_shared/tests/check_norms.py .` rc=0；文件内两集合无交集。
- [x] 1.2 写用例：`skills/_shared/tests/test_worktree_merge_check.py` 增四例——`(a)` 全 `docs/` 改动 → `non_program`；`(b)` 含 `skills/x.py` 改动 → `program`；`(c)` 未登记新目录 `foo/` → `program`（fail-closed）；`(d)` `program` 与 `non_program` 名单交集非空 → 报错退 `undetermined`。验证：实现前 (a)-(d) 红。
- [x] 1.3 实现：引擎删硬编码 `PURE_DOC_WHITELIST`（`:634`），改读声明面取值（经 `declaration_root` 路径解析，禁用模块位置推根——F-173 已登记同族缺陷，本 change 不得复用 `parents[2]` 取根）。验证：1.2 四例转绿；既有纯文档豁免用例不回归。

## 2. 改动性质判定（机械地板 + AI 复核）

- [x] 2.1 实现 `program_surface_state(dirpath, review_base)`：算 `status --porcelain -uall` ∪ `merge-base..HEAD` 全量路径，逐路径归类，输出四态 `program` / `non_program` / `ambiguous` / `undetermined`，`judge()` 输出增 `program_surface` 字段（含 `state` / `paths` / `judged_by`）。验证：字段出现在 `--json` 输出且四态可构造。
- [x] 2.2 行为载体语义复核口径落地：`skills/**/*.md` 与 `norms/**` 的改动由 AI 判「纯措辞级 / 行为变更」，判据写入 `skills/_shared/references/gate-rubric.md` §三 新增 `program_surface` 行（含「判不清即 `ambiguous`」）；[禁止] 把复核结果做成可配置开关。验证：rubric 行含四态与 fail-closed 表述；`check_norms.py .` rc=0。

## 3. 非程序改动短路（T1 / T2 共用）

- [x] 3.1 `skills/and-feature-qualify/references/verify-standards.md` 增条：`program_surface.state == non_program` → 跳过目标机供给 / `check` / `build` / `up` 与三层测试，验证义务由本地静态检查 + 内容面审计 + 一致性核对承接，结论记 `not_applicable`（[禁止] 记 `skipped(waived)`）。验证：条文含 `not_applicable` 与承接三项；`check_skill_copy_sync.py` rc=0。
- [x] 3.2 `skills/and-feature-admit/references/integration-standards.md` §八 增同款条：T2 消费**同一** `program_surface` 字段，[禁止] 两处各算一遍；`non_program` → T2 记 `not_applicable`。验证：条文引用同一字段名；§3.1 `waiver` 条款原样保留未被改写。
- [x] 3.3 写用例：`(a)` 仅 `docs/` 改动 → 判定 `non_program` 且在报告落 `not_applicable`；`(b)` 含 `norms/` 措辞级改动 → AI 复核判 `ambiguous` → 照旧全跑；`(c)` `skills/x.py` 改动 → `program` 全跑。验证：实现前 (a)-(c) 红、实现后绿。

## 4. 单分支轮 T2 同树短路（A 方案）

- [x] 4.1 引擎增单分支轮判定：合并对象数 == 1 ∧ master↔分支尖端 diff ⊆ (`non_program` ∪ `dev-notes/issues.md` ∪ `openspec/changes/`) ∧ 两侧指纹相等 → 输出 `t2_short_circuit: covered-by-qualify` 与两侧 fp。多分支轮或任一条件不成立 → 输出 `none`。验证：三类用例（单分支纯净 / 单分支含代码 / 双分支）输出符合预期。
- [x] 4.2 `gate-rubric.md` 增 `covered-by-qualify` 判据行（一等结局，非 waiver），写明「条件全机械可复核，任一项不可判即回退全跑」与「人工确认条款对 `waiver` 路径原样保留」。验证：rubric 行落位且不与 `:57` 冲突。

## 5. 三件套指纹承继

- [x] 5.1 `skills/_shared/templates/qualify-report.md` 增 `triad_fingerprint` 节（三件套各文件 sha256，体例小改）；`verify-standards.md` 增留痕义务。验证：模板节存在；`check_report_schema.py --type qualify` 对样例报告通过。
- [x] 5.2 引擎增对拍：`triad_fingerprint` 相等 → `triad_chain` 记 `inherited`；不等 → 全量复判。验证：用例 `(a)` 指纹相等 → `inherited`；`(b)` 改 `design.md` 一字节 → 全判；`(c)` 删 `requirements.md` → 全判。

## 6. 集成与 bootstrap（本 change 自指）

- [x] 6.1 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0；`python skills/_shared/tests/check_core_snapshot.py` rc=0。验证：三条命令 rc=0。
- [ ] 6.2 **bootstrap 双指纹留痕**：按 `gate-rubric.md` §五 记「分支口径 fp / master 口径 fp」两列入准出报告，并注明 `bootstrap.required=true` 的触发文件三项。验证：报告含两列 fp 且值可复算。
- [ ] 6.3 [必须] 合并后 master 侧复核：在 master 树复跑门禁与 `test_worktree_merge_check.py`，确认短路分支与 advisory 阶段的判定值一致；[禁止] 以 bootstrap 当层证据豁免。验证：master 侧复核结论入收口报告。
- [ ] 6.4 本迭代实跑一次「非程序改动」场景（可用纯 `dev-notes/` 改动触发），记录 `program_surface` 输出与报告 `not_applicable` 落位；保留输出片段。验证：输出含四态之一与路径清单。

## 7. 台账与归档

- [ ] 7.1 归档后由 `and-feature-admit` 关闭台账 D-16 / D-17 / D-18（三条同一 change 承载）。验证：三行移入关闭索引且关闭依据指本 change。
