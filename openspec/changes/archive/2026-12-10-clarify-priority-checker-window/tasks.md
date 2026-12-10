# Tasks

## 1. 纪律四时点消歧（F-37）

- [x] 1.1 实现：`AGENTS-priority.md` §七 纪律四改为「登记时点无即时机械校验（append 不跑 checker）→ 人复核上一行；机械一致性由 §十 checker 在 precommit / 收口套件断言——时点不同」
- [x] 1.2 实现：页脚刷新（版本 0.5 / 最后更新 2026-12-10）

## 2. 回归与文档影响

- [x] 2.1 回归：`check_norms.py .` 0 error / 12 warning（未新增）
- [x] 2.2 文档影响分析：改动在 `norms/flow/AGENTS-priority.md`；无代码 / checker 改动；无下游迁移
