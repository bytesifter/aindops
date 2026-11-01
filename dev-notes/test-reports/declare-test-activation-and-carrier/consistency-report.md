# change↔代码一致性核对报告 —— feature/declare-test-activation-and-carrier

- 时间：2026-11-01
- 档位（profile）：delivery
- 核对方式：openspec-verify-change 能力（只读）；核对对象 = 前置门禁口径重取的 change 列表，宿主逐个喂入（两个并行只读子代理独立核对，非实现者自核）
- 重取列表：`declare-test-activation-and-carrier`（source=branch）、`declare-test-units-obligation`（source=diff）

## 执行链路留痕（验证闭环 §三）

| 步骤 | 结果 |
|------|------|
| 执行入口门禁 | allowed=true（游离态 HEAD，非 master） |
| change 完整性前置门禁 | 携带 2 change，`--completeness-only` 双双 complete（15/15、11/11）→ 放行 |
| 本地镜像同步 | `local_copy_sync.py` mirrored=6（改动命中 skills/，运行期副本 = 本轮改的 skill） |
| 1 固化 | 落分支 feature/declare-test-activation-and-carrier，提交 182e84f |
| 2 同步主干 | merge master → Already up to date（步骤 3 不适用） |
| 4 一致性核对 | 本报告；可复核 CRITICAL 数=0 → 继续闭环 |
| 5 推送 | push -u origin 成功（Gitee 新分支） |
| 6 检出 | base clone fetch（bare 仓显式 fetch 分支）→ worktree add（182e84f）→ cd deploy |
| 7 ensure-ready | `check --json` → {"overall":"pass"} |
| 7 unit | 经入口 `test --layer unit`：andops pass（165 用例）、cli pass（100 用例），证据带 carrier=shared-runner |
| 8 warm / build / up | warm 不适用（入口未暴露该动词）；build 幂等成功（零清单）；up 建 ns 成功 |
| 9 systest / e2e | systest/andops pass（17 用例）；e2e pass（build→up→check→smoke→recycle×2 + entry-contract 全过） |
| 10 证据 | 4 份义务证据齐（latest/ 层/单位两件套；code_fingerprint=be80c712 绑定 HEAD）；门禁自证 `worktree_merge_check.py` allowed=true、三层 pass |
| 11 提交推送 | 验证产物提交 80c1e72 → push 成功 |

一次性工作产物：入口 `job_run` 输出域已用后即清（rm -rf，证据先归档后清）；目标机 worktree 保留（分支生命终点回收归 §八/admit 侧）。

## 结论字段

**可复核 CRITICAL 数：0**（带 `<file>:<lines>` 证据的 CRITICAL 个数）

## finding 分组

### declare-test-activation-and-carrier

- **WARNING** design.md 内部自相矛盾：决策 3 写「本仓实现 `shared-runner` 分支」，Risks 段仍写「本仓 deploy.sh 只实现 local 装配……shared-runner 装配由各项目入口按自己的声明实现」——实现期核实修正后 Risks 段旧稿残留（证据：openspec/changes/declare-test-activation-and-carrier/design.md:65 vs :85；deploy/deploy.sh:458-461 实际 shared-runner→job_run、其余 die）。无位置歧义、但属 change 产物内部矛盾，**核对只读不改**，留归档前人判或后继修正。判定依据：引用位置可直接复核。
- SUGGESTION `evidence_emit` 内嵌注释「§3.2 补：carrier 记 null」与行为不符（实际空 carrier 省略字段而非写 null；§3.2 无此约定）（证据：deploy/deploy.sh:192, 213；norms/AGENTS-test.md:114）。无行为影响。
- SUGGESTION carrier 的证据面约定散落（§3.2「必含字段」清单不含 carrier，实际散在 §10.1 与模板）（证据：skills/_shared/references/verification-pipeline.md:52；norms/AGENTS-test.md:114）。提示后继 change 在 §3.2 补指针。
- SUGGESTION 测试计划散文「三份证据」与「义务 4 份」数字歧义（unit 层有 andops / cli 两个义务单位）（证据：dev-notes/test-plans/declare-test-activation-and-carrier/README.md:33 vs :4）。机器读面权威下无行为矛盾。

### declare-test-units-obligation

- **WARNING** 受限解析器未拦截「多行折叠」value 指示符：`name: >`（或 `|`）被静默接受为名为 `>` 的单位而非报「声明不可解析」（证据：skills/_shared/worktree_merge_check.py:290-307, 315；deploy/deploy.sh:96-113 同构；norms/AGENTS-deploy.md:262 明令 [禁止] 折叠语法；畸形用例清单未含折叠：skills/_shared/tests/test_worktree_merge_check.py:310-328）。入口与门禁同规则解析、双方一致，fail-closed 性质不失守，故不判 CRITICAL；属 §10.1 形状禁令的执行缺口，留后继修正（双侧 + 用例）。
- SUGGESTION 全层豁免路径上损坏的声明面不被报告即放行（tu_err 仅在激活层检查）（证据：skills/_shared/worktree_merge_check.py:546-551）。语义可辩护，建议附非阻断提示。
- SUGGESTION 模板自称 report.md 结构「唯一权威」与 evidence_emit 实际渲染结构存在既有差异（证据：skills/_shared/templates/test-report.md:5 vs deploy/deploy.sh:219-227）。本 change 同轮改过两侧未收敛，属既有差异。
- SUGGESTION carrier 字段三处口径不一（§3.2 清单不含 / 模板「必带」 / deploy.sh 注释援引不实）（证据：norms/AGENTS-test.md:114；skills/_shared/templates/test-report.md:42；deploy/deploy.sh:192）。后继 change 引入，提示收口补正。
- SUGGESTION `AGENTS-test.md` §1.3「消费契约见 §10.1」指针落空（§10.1 仅承载声明面形态，无表态段内容）（证据：norms/AGENTS-test.md:65；norms/AGENTS-deploy.md:256-265）。锚点语法可达，指向语义存疑。

## 三态判定与继续依据

- 两 change 可复核 CRITICAL 数均为 0 → 按 verify-standards §三 判定（仅带 `<file>:<lines>` 证据的 CRITICAL 停下）**继续闭环**；WARNING / SUGGESTION 全部记账于本报告。
- 各维度：两 change Completeness 抽验全过（15/15、11/11 有实现证据）；Correctness 核心决策与代码一致（三态语义 / carrier 边界 / fail-closed 分派 / 义务锚点同源，均有单测锁定）；Coherence 无规范↔门禁硬矛盾。
