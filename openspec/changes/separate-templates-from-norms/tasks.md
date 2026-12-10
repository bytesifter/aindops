# Tasks

## 1. 模板 / 规范职责边界（D-41）

- [x] 1.1 实现：`AGENTS-docs.md` §1.8「模板双根」条——「骨架即规则正文」改「骨架即结构契约」；模板结构权威保留；模板内 [禁止] 新增判据正文；存量随模板下一次修订迁移
- [x] 1.2 实现：`skills/_shared/templates/README.md` 增「职责边界（D-41）」——结构权威 / 机械读骨架 / 新增判据禁止 / 存量随修订
- [x] 1.3 裁决：不整体搬迁 95 处存量模态句、不迁模板结构权威到 norms（理由见 design D1-D3）

## 2. 回归与文档影响

- [x] 2.1 回归：`check_norms.py .` 0 error / 12 warning；`check_skill_contracts.py` 0 命中；`.dsh` 镜像同步
- [x] 2.2 文档影响分析：改动在 `norms/core/AGENTS-docs.md` 与 `skills/_shared/templates/README.md`；无模板正文 / checker 改动
