# Tasks

文档影响：本 change 的产物即规范正文改写（第 1 / 3 组）；`docs/` 侧无产物需同步（判据：`norms/core/AGENTS-docs.md` §三 变更-文档映射对本类无 docs 任务）。

## 1. 判据落条

- [x] 1.1 在根 `AGENTS.md` §六.6「规范事实纪律」增「一次性迁移记录」判据与四类处置表（常驻 / 约定后果 / 文件修订记录 / 一次性），措辞与该族既有条目同风格，不新立 §；验证：`python skills/_shared/tests/check_norms.py .` rc=0，且 `grep -c "一次性迁移记录" AGENTS.md` ≥ 1
- [x] 1.2 四类表与 `design.md` D1 逐行对齐（判据 / 处置两列不得有第三种表述）；验证：逐行比对通过，差异为 0

## 2. 清点与清单复核

- [x] 2.1 按 `design.md` 附录逐条复核 18 处：重跑检索面（`考古` / `迁移` / `退役` / `拆除` / `回填` / `还原` / `搬移` / `存量边界`）于 `norms/`，确认动作项仍为 7 处、每处位置锚仍命中；验证：检索结果逐行对应附录，出现新增命中即停下补清单再继续
- [x] 2.2 复核「判类存疑」条目并在附录补原因（拆不动的按「保留 + 去时点」最小处置）；验证：附录每行动作项均带处置理由，无空理由行

## 3. 改写规范正文

- [x] 3.1 `norms/core/AGENTS-docs.md` §1.8 的「历史迭代目录」条改写为冻结形态定义：保留目录形态 / 身份锚 / `legacy/<树名>/<change名>/` / `test-reports/` / 空迭代不回填，删去时点与还原方法细目；验证：该条不再含 `2026-11-08` 与「认领键清单」，且上述五项要素逐项仍在
- [x] 3.2 同一节原 `:155` 段按 D4 拆分：删两次搬移的动作方法与「下游迁移指引」，把「无主文档处置」抽为独立常驻条；验证：该节不再含 `2026-11-08` / `2026-11-13` / 「守恒核对」/「映射清单」/「下游一次性」等一次性叙述（身份锚 token「考古还原，非当期产物」与常驻规则「考古归位」保留），且「无主文档处置」以独立条目存在（不再是长段内嵌）
- [x] 3.3 `norms/agents-defaults.yaml` 的 `layout.dev_notes` 注释改写：保留 `<merge日期>-<feat_dir>/` 与 `legacy/` 形态说明，删时点与还原细目；验证：注释不再含 `2026-11-08` 与「认领键清单」，YAML 仍可被 `load_fingerprint_excludes` / `load_gate_paths` 解析（`python skills/_shared/tests/check_no_loose_defaults.py .` rc=0）
- [x] 3.4 `norms/core/AGENTS-test.md` 删除「（从 `./norms/team/AGENTS-code.md` §三 迁移）」括注，保留「约定出处 = team 层」的语义；验证：该行不含「迁移」字样且仍指认 team 层为约定来源
- [x] 3.5 `norms/core/norm-ownership-contract.md` 的 3.x BREAKING 条补指针「旧形态迁移由 `and update` 承担」；验证：该条含该指针、不含搬移方法细节；同文件「已退役层名」条保持不动（`git diff` 该条为空）
- [x] 3.6 `openspec/config.yaml` 的 `context` 中历史迭代目录措辞与新判据对齐（去考古时点句）；验证：`context` 内无时点叙述（`2026-11-08` 等命中 0），身份锚 token「考古还原」保留，`openspec context --json` 仍能返回本仓根

## 4. 边界复核（禁改面）

- [x] 4.1 复核四个版本记录 / 变更记录段未被改动；验证：`git diff --stat -- norms/core/classify-contract.md norms/core/gate-contract.md norms/core/reclaim-contract.md norms/core/host-boundary.md` 为空
- [x] 4.2 复核 `norms/flow/AGENTS-openspec.md` §4.3（下游现行迁移指引）与 `norms/core/retired-names.yaml` 未被改动；验证：`git diff --stat` 对这两处为空
- [x] 4.3 复核 `openspec/changes/archive/` 与 `dev-notes/` 历史面零改动；验证：`git status --porcelain -- openspec/changes/archive dev-notes` 为空

## 5. 机械复核

- [x] 5.1 六检查器全绿；验证：`check_norms.py` / `check_norm_map.py` / `check_core_snapshot.py` / `check_docs.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 六条命令均 rc=0
- [x] 5.2 「历史迭代目录」类型要素自检并留痕：目录形态 / 身份锚 / `legacy/` 落点 / `test-reports/` 证据面 / 空迭代不回填五项逐项确认仍在；验证：五项结论写入本迭代 `test-reports/consistency-report.md`
- [x] 5.3 改写面时点叙述清零：在三处已改写文件上检索 `2026-11-08` 与 `2026-11-13`；验证：命中数 = 0（版本记录段中的日期不在检索面内）

## Workflow follow-up

- 归档阶段由 `and-feature-admit` 关闭台账 F-108，并复核 F-96（实现面）是否获得本条裁决锚后另行派发。
