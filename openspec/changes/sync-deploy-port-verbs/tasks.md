# Tasks

## 1. 契约表追平（`docs/architecture/system-model.md` §八）

- [x] 1.1 改写 `docs/architecture/system-model.md:133` 的 deploy 行「稳定契约」列：按 design D1 落「权威指针 + 计数 + adapter 暴露差异」——`动词面以 ./norms/AGENTS-deploy.md §三 为唯一权威（必备 7 / 可选 2）；本 adapter 暴露 8 个分发动词，例外 = prune（已暴露 · 判据待补）/ warm（未暴露）；+ 就绪状态 + 证据`。[禁止] 在该单元格逐名罗列 7 个必备动词（那会成为第二份清单）。验证：该单元格含 `./norms/AGENTS-deploy.md` §三 指针、「必备 7 / 可选 2」计数、暴露数 8 与两条例外；`grep -c "build / up / check / smoke / recycle" docs/architecture/system-model.md` = 0；`git diff` 未见逐名动词清单。
- [x] 1.2 同文件页脚（`:157-158`）只刷「最后更新」为本次内容变更日期，`版本` 保持生效产品版本 1.3.0（`./norms/AGENTS-docs.md` §1.4:91）。验证：`python skills/_shared/tests/check_docs.py .` 对该文件零 findings；页脚两字段齐备且无重复行。
- [x] 1.3 复核 §八 表头（`docs/architecture/system-model.md:131`）与「观察项」行（`:137`）同改后行不产生第二套动词说法；若需要消歧按 design Open Questions Q3 处理。验证：`git diff --stat docs/architecture/system-model.md` 仅该文件且改动集中在 `:131-133` 与页脚；人工复核记录「无第二份动词集」。

## 2. 同主题投影对齐（`compatibility.md` §3.1 与 `skill-map.md`）

- [x] 2.1 改写 `docs/architecture/compatibility.md:26` 的 deploy port 动词行，口径与 1.1 完全同构（指针 + 计数 + 暴露差异，不逐名罗列）；[禁止] 连带改 `:30` 能力声明与 `:92` 一致性测试最小集（design D4 / Open Questions Q2）。验证：`git diff docs/architecture/compatibility.md` 只含 `:26` 一行与页脚「最后更新」一行；该行与 §八 同为指针形态，且指针目标与计数一致。
- [x] 2.2 同文件页脚（`:139`）刷「最后更新」，`版本` 保持 1.3.0。验证：`python skills/_shared/tests/check_docs.py .` 零 findings。
- [x] 2.3 改写 `docs/reference/skill-map.md:180` 的动词族列举，与 1.1 同口径（指针 + 计数，不逐名罗列）；[禁止] 改同表其他行（含 `:138`）与 `:170` / `:185`。同步刷页脚（`:201`，`版本` 保持 1.3.0）。验证：`git diff docs/reference/skill-map.md` 只含该行与页脚；`check_docs.py` 零 findings。
- [x] 2.4 `deploy/README.md:22-30` 动词表补 `prune` 行（标注「可选 · 已暴露 · 判据待补」），措辞与 1.1 同口径、与本表既有 `wait` / `test --collect` 行风格一致；[禁止] 改该表其余行与 `:34-38` 派生口径小节（后者归 F-99，见 4.1）。页脚 [必须] 只刷「最后更新」（`:57`），`版本` 保持 1.4 不动——1.5 由同批 F-99 的 change（`document-async-verbs-and-ns-derivation` tasks 1.3）一次性提升，避免三处各改一次。验证：`git diff deploy/README.md` 只含新增一行与页脚「最后更新」；`grep -n prune deploy/README.md` 命中行含「可选」与「判据」。

## 3. 集成对拍（指针可解析 + 计数与实况一致）

- [x] 3.1 **指针与计数对拍**：① 断言 §八 单元格含 `./norms/AGENTS-deploy.md` §三 指针；② 从 §三:82-94 抽取 [必须] 与「可选」动词，计数须为 7 / 2，与单元格声明相等；③ adapter 暴露计数须等于 `deploy/deploy.sh:1909-1919` 的分发分支数（8）。验证：一次性脚本（不入库）输出「指针命中 / 必备 7 / 可选 2 / 暴露 8」，证据落 `dev-notes/feature/2026.11.24-entry-contract-convergence/test-reports/`；任一不等即停。
- [x] 3.2 **例外逐条可指认**：断言 §八 行含 `prune` 的「已暴露」与「判据待补」、含 `warm` 的「未暴露」，且不出现「已闭环 / 已回收」类措辞。验证：`grep -n "prune" docs/architecture/system-model.md` 命中行含「可选」与「判据」两词；命中行不含「已完成」/「已闭环」。
- [x] 3.3 **旧串零命中**：`grep -rn "build / up / check / smoke / recycle" docs/` 返回 0 命中（`docs/` 全域）。验证：命令退出码非 0 即该串已清除；若有命中逐条判定为「非动词面表述」并记理由。
- [x] 3.4 **规范与链接守卫**：`python skills/_shared/tests/check_docs.py .` rc=0 且 `openspec validate sync-deploy-port-verbs --strict` rc=0。验证：两命令输出与退出码留证据。

## 4. 交接与台账回写（跨域 · 窗口）

- [x] 4.1 **F-99 交接（help 面与派生口径，不含动词表行）**：`deploy/deploy.sh:26-33` 的 usage 缺 `wait` 与 `test --collect`、`deploy/README.md` 缺 `--branch` 缺省与 detached 后果的口径 → 均归 F-99 的 change（`document-async-verbs-and-ns-derivation`，`dev-notes/issues.md:59`）。配对约束：本 change [禁止] 改 usage 与 README `:34-38`；F-99 [禁止] 改 README `:22-30` 动词表（`prune` 行归本 change 2.4）。验证：交接记录含两侧行号；`git status --short deploy/deploy.sh` 为空。 <!-- cross-domain -->
- [ ] 4.2 **F-89 台账证据回写**：把证据指针由 `docs/architecture/system-model.md:116` 修正为 `:133`，并附本 change 的关闭依据（三份文档对拍结果）。写动作经治理线单写者（`and-workitem-register` / `and-workitem-close`），[禁止] 在本 change 内直接改台账状态列。**阻断事实（2026-11-24）**：`ledger.py` 的 `update` 事件 schema 仅接受状态 / 去向 / 评分 / 优先级四列（`EVENT_CHANGE_KEYS`），证据列不可经事件流改写；直接改投影会破坏「投影 ≡ render(events)」对拍。**处置**：由 `and-feature-admit` 归档阶段在 `close` 事件的「关闭依据」中写入 `docs/architecture/system-model.md:133` 与三份文档对拍结果，或另立 change 扩展事件类型；本 change 内不做台账写动作。验证：`python skills/_shared/tests/check_issue_ledger.py` rc=0；关闭事件落地后回填。 <!-- cross-domain -->
- [x] 4.3 **F-53 窗口边界记录**：prune 判据四步（`./norms/AGENTS-deploy.md` §3.2:149-153）不在本迭代窗口（派发集见 `dev-notes/feature/2026.11.24-entry-contract-convergence/README.md:5`，F-53 未入选），本 change 只交付契约表挂靠点与「判据待补」表述；留复议触发点 = F-53 判据落地后回改该单元格状态。验证：交接与复议触发点记录可指认；本 change 的 diff 不含 `deploy/` 与 `./norms/` 任何改动。 <!-- window -->

## Workflow follow-up

- 归档本 change 由 `and-feature-admit` 在 master 侧执行（`openspec archive sync-deploy-port-verbs`），前提是第 3 组对拍证据齐备且第 4 组交接已记录。
- F-89 的台账关闭经归口流程（`and-workitem-close` 或 admit 归档阶段批量归口），不在本 change 的文件改动内完成。
- Q1 已于 2026-11-24 裁决（采纳 B：指针 + 暴露差异），不再回改工件；若后续裁决「消费面 / 运维面」分族，则需另开 change：该裁决会同时改 `./norms/AGENTS-deploy.md` §三 的模态分组与三份文档的表述形态，超出本 change 的文档面边界。
- 若人裁决 Q2 纳入 `compatibility.md:30` / `:92`，在本 change 追加一行级任务即可，不需新开 change。
