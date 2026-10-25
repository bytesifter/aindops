# Tasks

## 1. 机器域 runner 镜像供给

- [x] 1.1 编写 runner 镜像供给 / 就绪的 shell 用例（预期先行失败）：供给后 python / node 栈 runner 镜像可从本地 registry 拉取、check 含 runner 可达项；验证：用例落 `skills/and-machine-manage/tests/` 且当前失败
- [x] 1.2 实现供给能力单元：runner 镜像预热（`<REGISTRY>/<规范路径>`，版本 / 路径取机器声明面或 defaults，决策见 design Open Question）；验证：1.1 用例转绿，101 上 `provision` 分段干跑显示新增单元
- [ ] 1.3 实现 check 的 runner 可达判定（缺失非零 + 可操作原因）；验证：删除本地 runner 镜像后 check 非零并报引用，恢复后转绿
- [x] 1.4 更新 `skills/and-machine-manage/references/` 供给 / 就绪正文（runner 枚举、非应用制品定性）；验证：与 spec delta 的枚举一致

## 2. deploy/ 零工作负载入口

- [x] 2.1 编写动词契约校验脚本（按 spec 场景断言 build / up / check / smoke / recycle 的退出码与读面，预期先行失败）；验证：脚本可执行且当前失败
- [x] 2.2 实现 `deploy/project.yaml`（首键 = 镜像命名空间，清单为空）与 `deploy/envs/` 最小声明；验证：YAML 可解析、清单为空
- [ ] 2.3 实现 `build`（空清单幂等成功、零镜像产出）与 `up`（仅幂等建 ns、无工作负载）；验证：2.1 脚本对应断言转绿
- [ ] 2.4 实现 `check --json`（overall / reason 契约、凭据缺失优先）与 `smoke`（ns + 入口存活）；验证：2.1 脚本对应断言转绿，无凭据场景给 reason
- [ ] 2.5 实现 `test --layer unit|systest`：runner Job + hostPath 挂载本分支 worktree + 自举 ns + junit 落约定路径 + 收集方派生 `summary.json` / `report.md` 落 `dev-notes/test-reports/`；验证：在未 build / up 的干净分支上独立执行 unit 成功产出证据（spec 场景「unit 独立于 build / up」）
- [ ] 2.6 实现 `test --layer e2e`（全动词演练，自闭环本分支 ns）与 `recycle`（幂等回收 ns + tag）；验证：e2e 证据产出且 status=pass，recycle 重入 rc=0

## 3. 收口流程与流水线契约改写

- [x] 3.1 改写 `skills/_shared/references/verification-pipeline.md`：§一 unit 步骤行与偏序说明去"本地 / 不等待目标机"，改"目标机 ns Job、先于 build、经入口"；§四 unit 产出点同步；G0 就绪门覆盖扩展到 unit（design 决策 6）；验证：通读无"本地 unit"残留，`unit < build < up < systest < e2e` 偏序不变
- [x] 3.2 改写 `skills/and-feature-qualify/SKILL.md` 与 `references/verify-standards.md`：unit 经入口 `test --layer unit` 执行，删"本地先跑 / 本地必跑 / 本地（零依赖）"口径；验证：grep「本地」仅剩合法语境（一致性核对等只读场景）
- [x] 3.3 排查并修订 `skills/and-feature-admit/references/integration-standards.md` 同口径表述（若有）；验证：grep 两仓 skill references 无残留
- [x] 3.4 运行 `python skills/_shared/local_copy_sync.py` 同步 skill 副本并跑副本一致性检查；验证：0 不一致

## 4. 声明面与文档

- [x] 4.1 `.opencode/andops.yaml` `env: "skip"` → `"auto"`（注释同步）；验证：and-env-ready 诊断读到 auto 且识别标准入口
- [x] 4.2 `openspec/config.yaml` context 目录结构补 `deploy/`（含一行放置说明）；验证：与实际目录树一致
- [x] 4.3 更新 `docs/` 中"andops 无部署域 / 不适用"类过时表述（仅 `docs/`，不动 dev-notes 历史文档）；验证：grep `docs/` 无过时表述

## 5. 端到端验证

- [ ] 5.1 全链路一次：101 供给（runner 就绪）→ 推送本分支 → skill 检出目标机 worktree → 依次 `test --layer unit` / `systest` / `e2e`；验证：三份证据 `summary.json` status=pass、`code_fingerprint` 与代码树一致、`report.md` 与 summary 数字一致
- [ ] 5.2 全量回归：pytest 共享套件（含 `check_norms.py`、`check_skill_contracts.py`）经新载体通过；验证：退出码 0、无新增失败
