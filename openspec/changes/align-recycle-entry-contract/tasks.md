# Tasks：align-recycle-entry-contract

## 1. 三方案文档（新契约先行，计划绑树）

- [x] 1.1 落 `dev-notes/requirements/align-recycle-entry-contract/README.md`：薄引用上游（`add-reclaim-reference-and-evidence/README.md` §三承接行）+ AGENTS-deploy §3.2 判据指针，不复制判据正文；验证：与上游承接表逐行对应，含 BREAKING 标记
- [x] 1.2 落 `dev-notes/proposals/align-recycle-entry-contract/README.md`：本仓技术方案（沉淀 design D1-D4 决策）；验证：与 design.md 一致，含快照类型闭集与退出码聚合表
- [x] 1.3 落 `dev-notes/test-plans/align-recycle-entry-contract/README.md`：D4 五场景矩阵 + 真集群外部效度验证一条，各场景标 needed 层；验证：场景与 design 矩阵一一对应，含「计划先于实现提交」顺序说明

## 2. verb_recycle 重写（§3.2 四步）

- [x] 2.1 快照采集函数：kubectl 批量采集七类拉取声明（Deployment/StatefulSet/DaemonSet/ReplicaSet/Job/CronJob/Pod）全 ns 镜像引用，排除目标 ns；空集合法、采集失败全停；验证：单元路径经测试桩覆盖（场景 5）
- [x] 2.2 四步主流程：删 ns 前读运行态 → 快照 → digest 判据（候选∩快照）→ 四态聚合；去 `|| true`；退出码 0/1/2 按 D3；验证：代码走查对照 §3.2 :126-131 四步逐条落位
- [x] 2.3 `--json` 机器读面：四态报告 JSON 分支，与入口既有 AM_JSON 约定同构；验证：`--json` 输出可解析且含逐项状态与聚合退出码

## 3. 契约测试同步（场景矩阵，离线确定性）

- [x] 3.1 假 kubectl 桩：临时目录 PATH 注入，五场景桩行为从真实 kubectl 输出样例固化；验证：桩在无集群环境可跑，数据形态附样例出处注释
- [x] 3.2 断言矩阵落地：保留幂等重入 rc=0（「已不存在」态）；新增已回收/仍被引用/删除失败 rc=1/快照全停 rc=2 四用例；清除 :32 的 `|| true` 前置依赖；验证：五场景全绿，且对旧实现跑新断言确认能打红（防断言失效）
- [x] 3.3 测试计划对账：`test-plans/align-recycle-entry-contract/` 各场景与实际用例一一对应；验证：计划→用例映射表无缺行

## 4. 入口契约文档同步

- [x] 4.1 `deploy/README.md` :27 recycle 承诺行改四态口径（幂等重入 rc=0 保持；删除失败/快照全停非零）；验证：README 与实现行为逐条一致，无过时承诺

## 5. 集成验证

- [x] 5.1 全链契约测试跑（entry-contract.test.sh 五场景 + 既有全动词链）；验证：全绿——离线矩阵 24 PASS / 0 FAIL / 5 SKIP（含实施期补 5-h/5-i；`evidence-contract-offline.md`）；101 e2e 全动词链（build→up→check→smoke→recycle×2→entry-contract 挂载）rc=0
- [x] 5.2 部署验证层对测试环境真集群跑一次真实 recycle（幂等重入 + 空候选路径）；验证：真实环境 rc=0 且报告结构完整，证据指纹入库——101 真集群 recycle 首跑 rc=0（死引用快照经 rc=8 档不再全停）、幂等重入 rc=0（「已不存在」态）、runner 基建镜像零误删（Running 过滤生效）；真集群暴露的两个边界缺陷已修复并回灌契约矩阵（5-h/5-i），二次打红留痕
- [x] 5.3 四层测试按新契约重跑（计划已绑树）；验证：test-reports 落 `dev-notes/test-reports/`，指纹覆盖含三方案文档的树——101 四层重跑全 pass（unit/andops、unit/cli、systest/andops、e2e），证据已回传 `latest/`；入口 fingerprint 单一权威对齐引擎（governance 排除漂移修复）后证据指纹 87fd437f == 门禁 code_fingerprint，judge 预演 allowed=True（per_layer 全 pass + per_check pass + docs_triad 全 ok）

## Workflow follow-up

- 按 qualify 流程走本 change 准出（三方案已备，门禁应一次通过——本 change 即新契约的首个全流程样本）。
- 准出后执行 and-feature-admit 完成准入。
- myagent / mynewapi 两仓的同型入口改造由各仓引用本 change 的 design 与实现自建 change 承接。
