# define-test-completeness-contract

测试完备性契约：为 `norms/AGENTS-test.md` 补四条完备性条款——用例计数口径（消灭 pytest 原子计数与 shell 套件计 1 例的双口径）、场景覆盖核对（每个 openspec 行为契约场景至少被一个具名测试锁定，归 §4.2 门禁）、systest 接口清单核对（触达 ⊇ 全集，fail-closed，对齐镜像清单范式）、systest / e2e 载体语言（跟随载体声明，与被测应用语言解耦）。规范文本改写，`skip_specs: true`；动机与证据见 `proposal.md`，决策见 `design.md`。
