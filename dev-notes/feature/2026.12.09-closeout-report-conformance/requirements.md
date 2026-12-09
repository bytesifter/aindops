# 迭代需求：closeout-report-conformance

- 分支：feature/closeout-report-conformance
- 批次：2026.12.09

## 需求清单

- R-1 冻结 test-plan 口径一致：`2026.11.13-closeout-chain-gaps/test-plan.md` 的散文表与表态段对 systest 给出同一结论（needed / 是），并留更正注记（F-45）
- R-2 真实报告体例机械断言：`check_report_schema.py --report` 判死缺 `档位（profile）`、重复必填节、步骤表不足 11 行、结局非法、步骤 4 缺「可复核 CRITICAL 数」、步骤 4 执行但缺 `consistency-report.md`（F-06）
- R-3 报告计数 ↔ 证据面机器对拍：要点证据行按固定语法书写，`--evidence-root` 下与 `summary.json` / `checks/*.json` 逐项比对（F-166，形态 C）
- R-4 准出步骤 10 命令与 CLI 一致：`verify-standards.md` 记为 `--report <路径> --evidence-root <latest>`，可字面执行（附带消解未登记的待登记-5）
- R-5 六检查器入证据根：`deploy/project.yaml` 的 `static_checks` 声明 6 项，证据落 `latest/checks/<name>.json` 并带代码指纹，门禁逐项可判（F-167）
- R-6 既有红清零：`check_skill_contracts` 在 master 上的 2 处退役词注记命中修绿（`rc=1` → `rc=0`），作为 R-5 的声明前置
- R-7 e2e 证据可复算：`latest/e2e/summary.json` 含 `timing` 与逐动词 `steps`，不再只有整包 1 例结论（F-168）
- R-8 计划通过标准可寻址：`AGENTS-test-flow.md` §1.1 增「通过标准以证据根判据陈述」；旧计划（2026.11.26）两行通过标准追加更正注记、正文不改（F-167 / F-168）
- R-9 F-170 复核销账：复核 `2026-11-28-diagnose-cli-runner-spawn-flaky` 的交付事实并在准出报告记去向，不重做实现（F-170）

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P2 | 冻结文档单点口径失真，一次修正永久消除；成本一行 |
| R-2 | P2 | 报告体例长期不可核，脱模板只能靠人发现；改动集中在一个校验器 |
| R-3 | P2 | 计数写反无拦截点，下游按报告取数即错；固定语法成本低于新增节 |
| R-4 | P2 | 调用点命令与实际 CLI 不符，每轮靠人纠正；一行文档修正 |
| R-5 | P1 | 检查器结果无证据根、无指纹绑定，是 F-167 本体；声明后门禁可判 |
| R-6 | P1 | 阻塞 R-5：声明即硬门禁，红项未修则全员阻断 |
| R-7 | P1 | e2e 证据不可复算，计划与执行互不指认；须真跑验证 |
| R-8 | P1 | 根因制度面：不落此判据，下一轮仍会写出不可寻址的通过标准 |
| R-9 | P2 | 已交付项的台账销账，避免重复实现与承接失真；只做复核 |

## 判据摘要

- R-1：同文件表态段与散文表 systest 均为「是 / needed」；`git diff` 仅目标行与注记行
- R-2：六类缺陷样例各判红、全合规样例判绿；既有 6 例单测不回归
- R-3：伪造证据根下计数不符判红、相符判绿；不传 `--evidence-root` 时只校语法
- R-4：按文档命令字面执行 `rc=0`；文档内可检出 `--report` 与 `--evidence-root`
- R-5：`static_checks` 六项可解析；`test --layer static` 产 6 份带指纹的 `checks/<name>.json`；`worktree_merge_check` 的 `per_check` 全 `pass`
- R-6：`python skills/_shared/tests/check_skill_contracts.py` `rc=0`（旧名 0 命中）
- R-7：e2e `summary.json` 含 `timing` 与 `steps`（7 个演练动词键），`counts.cases=1`
- R-8：§1.1 可检出「证据根 / 可寻址」判据句；旧计划两处注记存在且 `git diff` 仅新增行
- R-9：准出报告「实施发现 + 去向」含 F-170 行（指向归档 change），无新增重复实现提交

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 使用 AINDops 的下游项目 | 准出报告体例校验变严：新报告须含 `档位（profile）` 行、唯一必填节、步骤 4 可复核 CRITICAL 数 + `consistency-report.md`、证据行固定语法 | 是（准出前置门变严，随 `aind update` 生效） | 无（随分发生效，不由下游 change 承载） |
| 使用 AINDops 的下游项目 | 迭代 `test-plan.md` 的「通过标准」须以证据根判据陈述（新增规范义务） | 是（规范新增义务） | 无（随规范分发生效） |
