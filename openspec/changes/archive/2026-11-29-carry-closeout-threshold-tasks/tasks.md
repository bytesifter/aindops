# Tasks

## 1. 判定表定稿与现状复验

- [x] 1.1 逐条复验 `design.md` §D1 表中 13 行的现状证据仍成立（核 `deploy/deploy.sh:38` / `:2522` / `:2048` / `:2302` / `:2382` / `:1639`、`deploy/tests/entry-contract.test.sh:1407` / `:1410`、`skills/and-env-tidy/SKILL.md:73`、`norms/flow/governance-standards.md:67` / `:109`、`docs/reference/contracts/evidence.md` 存在性）；任一行证据过期即在表中改写行号与结论。验证：13 行逐条打勾记录（复核命令与输出摘要）入本迭代 `test-reports/`。
- [x] 1.2 把第 8 行（9.4 台账）的处置明细写成关闭依据草稿：F-65 关闭依据 = 本 change + 判定表；F-36 / F-46 行号漂移的当前真实行号（`:2302` / `:2382` / `:1639`）与建议改法。验证：草稿落本迭代 `test-reports/ledger-closeout-draft.md`，逐条带 `dev-notes/issues.md` 行号；[禁止] 在本树改 `dev-notes/issues.md`。

## 2. 治理侧 `prune` 调用点写实（reclaim 6.2）

- [x] 2.1 改 `norms/flow/governance-standards.md` §四 / §五：清理动作写法由散文「经入口 `prune`（入口未暴露 → 记原因）」改为真实调用形态 `deploy/deploy.sh prune --scope images|ns|tmp [--dry-run]`，保留「入口不可用（如目标机不可达）→ 记原因」降级分支；判据仍指 `./norms/flow/AGENTS-deploy.md` §3.2，[禁止] 复述。验证：`python skills/_shared/tests/check_norms.py .` rc=0，且该文件可检出 `--scope` 与 `--dry-run` 两处命令形态。
- [x] 2.2 改 `skills/and-env-tidy/SKILL.md` 义务段同口径（真实调用 + 降级分支 + 人工确认前提），[禁止] 复述判据正文。验证：`python skills/_shared/tests/check_skill_contracts.py .` rc=0；该段不含三条 `prune` 判据正文（人工比对 §3.2）。
- [x] 2.3 复核治理报告模板与相邻消费方未被写坏：`skills/_shared/templates/governance-report.md` 的「经入口 `prune`」列值仍成立（若需增「命令形态示例」，只加一行、不改表头）。验证：`python skills/_shared/tests/test_report_contract.py` rc=0；模板表头列数与 `skills/_shared/report.py` 渲染一致（就地渲染冒烟一次）。

## 3. 文档映射收口与指针修正（evidence 6.3）

- [x] 3.1 修正活跃面指针：`docs/architecture/contracts/evidence.md` → `docs/reference/contracts/evidence.md`（在 `norms/core/AGENTS-test.md` §3.2 承接项、`skills/and-feature-qualify/references/verify-standards.md` 与 `skills/and-feature-admit/references/integration-standards.md` 中出现的旧路径逐处核）；归档 change 与历史报告 [禁止] 回改。验证：全仓活跃面 `Select-String 'docs/architecture/contracts/evidence'` 零命中（`openspec/changes/archive/` 与历史 `dev-notes/` 除外，逐文件列出豁免依据）；`python skills/_shared/tests/check_docs.py .` rc=0。
- [x] 3.2 按 `./norms/flow/AGENTS-docs-flow.md` §二 变更-文档映射逐行核对本 change 的文档承接项（含 `docs/reference/contracts/evidence.md` 与 `docs/reference/contracts/reclaim.md` 是否需要同步指针）。验证：核对表（逐行：变更 → 文档 → 结论）入本迭代 `test-reports/`；`check_docs.py .` rc=0。

## 4. 1.4 评审结论（通道口径与非目标边界）

- [x] 4.1 按 `design.md` §D7 的结论在评审轮逐条确认：① 通道 1 退通道 2 的 fallback（忽略件静默连带删除 → 判据①必须文件粒度取证）② 脏工作区一律走通道 2 ③ 非目标边界四条。验证：评审无异议记录（逐条签认）入本迭代 `test-reports/`；若有异议，按异议改 §D7 后重确认。

## 5. 运行级批清单（不在本机伪造）

- [x] 5.1 把判定表第 2 / 4 / 6 / 9 / 10 / 11 / 12 行的执行命令、预期输出与门槛整理成「目标机运行级批」：逐条含目标机 `115` base clone 内工作树要求、命令、rc 预期、证据落点。验证：清单落本迭代 `test-reports/threshold-carry-plan.md` §5（`test-plan.md` 属三件套、随后续起草落盘，届时并入对应节）；本机 `bash` 现状复验记录（`bash -c 'echo BASH_OK'` rc=1）同节留痕，作为「本机不可代跑」的证据。
- [x] 5.2 本机可跑的四项守卫先跑通并留 rc：`check_norms.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `test_report_contract.py`。验证：四条命令 rc=0，逐条命令与 rc 入 `test-reports/`。

## 6. 9.2 演练触发点（不伪造演练）

- [x] 6.1 写演练前置清单：对象来源（最近治理报告稳定小节「已合并载体残留（无主）」/「目标机分支残留（无主）」）、通道 1/2/3 各 ≥1 的挑选要求、逐对象授权形态、四态 + `path` / `proof` 落 `dev-notes/governance/<ts>/report.md`、判据指针 `./norms/flow/discard-standards.md` §九。验证：清单写入本迭代 `test-reports/threshold-carry-plan.md`「9.2 演练前置清单」节（三件套起草轮并入 `test-plan.md`）；[禁止] 写「演练完成」类**陈述**——`Select-String '演练完成'` 的每处命中 [必须] 同句含 `[禁止]` / `不写` / `不执行` 等否定语，无阳性宣称。

## 7. 集成验证

- [x] 7.1 全量本地守卫：`check_issue_ledger.py` / `check_demand_backlog.py` / `check_norms.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_docs.py` / `test_report_contract.py` 全部 rc=0；`pytest skills/_shared/tests -q` 全绿。验证：逐条 rc 入 `test-reports/`。
- [x] 7.2 判定表与证据对拍：13 行每行的「现状证据」都能在本树找到（行号可达 / 文件存在），「归宿」与「验收形态」无悬空（每行都有可执行命令或可指认交付物）。验证：对拍表（13 行 × 证据可指认 是/否）入 `test-reports/`，无一行「否」。

## Workflow follow-up

- 目标机运行级批（第 2 / 4 / 6 / 9 / 10 / 11 / 12 行）随 `and-feature-qualify` 的部署 / 验证轮执行；不可达记原因，[禁止] 判通过。
- 9.2 演练由 `and-feature-discard` 在治理轮按 §九 执行，证据落 `dev-notes/governance/<ts>/report.md`。
- 归档后由 master 侧 `and-workitem-close` 关闭 F-65（依据 = 本 change + 判定表 + 目标机批记录），并 `update` F-36 / F-46 的过期行号。
