# 迭代需求：2026.11.12 declare-priority-rules

- 分支：feature/declare-priority-rules
- 批次：2026.11.12

## 需求清单

- R-1 建立工作项优先级**打分判据正文** `norms/AGENTS-priority.md`（唯一权威）：五维标签制（每维 0–5 闭集 + 证据锚）、计分公式与两条保底、分带语义（阅读用）与「按总分降序取前 N」排序协议、行内自解释记法、AI-native 成本弃用清单、判据不可达降级。
- R-2 打分**数值**落 `norms/agents-defaults.yaml` 的 `priority:` 段（权重 / 保底 / 分带切线 / 取数 N），判据正文只引用不写死（`AGENTS.md` §六.5）。
- R-3 根 `AGENTS.md` 增加**加载入口**：§二 触发层一行 + §四 触发条件补「工作项登记与定级」，使 agent 在登记 / 定级 / 排批次时能发现判据。
- R-4 问题台账 `dev-notes/issues.md` 头部增加**就近指针**（定级按判据），其余台账规则与数据不动。
- R-5 判据与数值**静态自检**通过：`check_norms.py` errors 0、`check_skill_contracts.py` 0 命中、`check_issue_ledger.py` rc=0、`priority.weights` 五维之和 = 100。

## 优先级

| 序号 | 总分 | 优先级 | 依据 |
|------|------|--------|------|
| R-1 | 68 [4,4,1,4,4] | P0 | 判据缺席使定级不可复核（D1=4 失真）且每迭代定级都发生（D2=4）；修完解锁其余全部需求项（D4=4） |
| R-3 | 60 [4,3,1,3,4] | P1 | 判据不可发现即死文档（D1=4）；每轮登记发生（D2=3）；成本=两行路由（D5=4） |
| R-5 | 56 [3,3,1,3,5] | P1 | 判据质量无守卫会漂移（D1=3）；静态自检零介入（D5=5） |
| R-4 | 47 [2,3,1,2,5] | P2 | 记录 / 口径层（D1=2）；一行指针成本近零（D5=5） |
| R-2 | 44 [3,2,0,2,5] | P2 | 数值写死违反默认值分离（D1=3 记录口径）；纯机械搬运（D5=5） |

> 优先级按 `norms/AGENTS-priority.md` 五维打分；本迭代即判据的首次自举应用。档位为分带阅读值；执行顺序按总分降序（R-1 → R-3 → R-5 → R-4 → R-2）。

## 判据摘要

- R-1：`norms/AGENTS-priority.md` 存在且含「最后更新 / 版本」元数据；`check_norms.py .` errors 0；文件含可执行四步、五维标签表、两条保底、行内记法、弃用清单与 §九 降级各一节。
- R-2：`agents-defaults.yaml` 含 `priority:` 段；`python -c` 读取后 `weights` 五值之和 = 100，`bands` / `floors` / `pick_n` 键齐；正文对权重不出现字面数字（以 `priority.weights.*` 键引用）。
- R-3：`AGENTS.md` §二触发层含 `./norms/AGENTS-priority.md` 行（触发条件=登记问题、定级需求、排批次时）；§四触发层说明含「工作项登记与定级」；`check_norms.py .` errors 0（层归属双向一致）。
- R-4：`dev-notes/issues.md` 头部含一行指向 `norms/AGENTS-priority.md` 的定级指针；`check_issue_ledger.py .` rc=0；该文件 diff 仅新增 1 行。
- R-5：四条静态检查（norms / contracts / ledger / 权重和）退出码全 0，输出留痕本迭代 `test-reports/`。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| and-feature-qualify | `references/verify-standards.md` 加判据指针（需求定级义务） | 否 | 拟立 `wire-priority-contract-consumers` |
| and-feature-admit / and-env-tidy / and-feature-discard | 各自标准加判据指针（登记义务） | 否 | 同上 |
| check_issue_ledger.py | 补四条机械断言（P0⇒待修 / 已派发⇒change 存在 / 量化锚 / 归档收口） | 否 | 同上 |
| dev-notes/issues.md | 既有行按新记法回填分数 | 否 | 下一轮 admit / tidy 顺手重算（判据 §九） |
