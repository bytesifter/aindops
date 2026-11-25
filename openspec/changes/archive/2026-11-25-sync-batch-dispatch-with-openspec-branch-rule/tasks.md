# Tasks

> 判据指针：本 change `design.md` D1-D3；冲突两处正文 `norms/AGENTS-openspec.md:130-131` 与 `skills/and-workitem-register/references/ledger-standards.md:80`。

## 1. 规范条文修订

- [x] 1.1 `norms/AGENTS-openspec.md` §「分支兜底」段：保留「单 change → DSH name 传 change 名、分支 `feature/<change>`」句，增「批次派发例外」子条（树名 = `<feat_dir>`、分支 `feature/<feat_dir>`、change 与分支无绑定由页脚 `**change 清单**` 承载）+ 判据三条（design D2）+ 指针（`ledger-standards.md` §八）；验证：该段内检索 `批次派发例外` 命中且不含流程细节复述，`python skills/_shared/tests/check_norms.py .` rc=0
- [x] 1.2 `skills/and-workitem-register/references/ledger-standards.md` §8.1 第 5 步加指针回指 openspec 条（一句话，不复述规则正文）；验证：该行含 `AGENTS-openspec.md` 与锚点，`check_skill_contracts.py`（无位置参数）rc=0

## 2. 一致性复核

- [x] 2.1 交叉引用一致性：以推演表核对「单 change 场景」「批次场景」「改测试机场景」三种下两侧条文结论一致，记录于迭代 `design.md`；验证：三种场景各一行结论，冲突 0
- [x] 2.2 机械复核样例：对本轮批次树 `workitem-object-model` 跑 `ledger.py dispatch-verify --feat-dir workitem-object-model --item D-29 --item D-32 --item F-115 --item D-37 --require-worktree`；验证：输出 `ok: true` 且 `entry` 字段如实
- [x] 2.3 全量检查：`python skills/_shared/tests/check_norms.py .` rc=0、`python skills/_shared/tests/check_skill_contracts.py .` rc=0

## Workflow follow-up

- 准出：`/and-feature-qualify` 收口本迭代；归档时按承接反查关闭 F-115。
