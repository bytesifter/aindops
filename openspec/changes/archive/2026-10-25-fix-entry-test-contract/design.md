# Design: fix-entry-test-contract

## Context

见 proposal.md——三个缺陷均有 file:line 证据。约束：`deploy.sh` 是零工作负载入口（动词契约见 `deploy/README.md`）；证据布局唯一权威 = `norms/AGENTS-test.md` §3.2（`latest/e2e/summary.json` 整项目一份；`latest/<层>/<app>/` 每应用一份）；G3 门禁（`worktree_merge_check.py`）按该契约解析，[禁止] 为迁就 producer 缺陷改门禁。master 已有 5 个 `fix(deploy):` 逐缺陷修先例（`01fb6a9` 等），本 change 沿该节奏。

## Goals / Non-Goals

**Goals:**

- 入口产出的每一份证据都落在自家 G3 门禁可解析的契约路径上（producer/gate 闭环）
- unit 层恢复仓库运行时用例的真实覆盖面（shared + article + CLI）
- 入口自身契约测试进入 systest 链路，缺陷 ① 获得每次全链验证的免费回归守卫

**Non-Goals:**

- 不改 G3 门禁、`AGENTS-test.md` §3.2 契约、package.json、cli 源码
- 不重排应用分类学（不引入 project.yaml 应用清单——测试应用口径维持计划声明的 andops + cli 两份，systest/e2e 单份）
- 不做 runner 镜像内容改造（npm 依赖不入镜像——机器域改造属后继）

## Decisions

1. **修 producer 不修 gate**：e2e 落点在 `evidence_emit` 按层特判（`latest/e2e/`），替代方案「G3 兼容 `e2e/*/summary.json` glob」被否——契约权威在 AGENTS-test §3.2，门禁追 producer 的 bug 会让错误布局合法化。summary.json 内保留 `"app": "andops"` 字段（G3 不读 e2e 的 app 键，信息无损）。

2. **unit 双 Job、单应用单证据目录**：python Job 一条命令跑两个 pytest 目标（`python3 -m pytest skills/_shared/tests skills/and-article-validate/tests -q --junitxml=...`）——pytest 原生多目标出单 junit，`evidence_emit` 的 testsuite 子节点求和逻辑零改动，app=andops；CLI 用独立 node Job（`job_run` 参数化镜像与脚本），app=cli → `latest/unit/cli/`。备选「单 Job 双容器」被否：Job 模板复杂度不值（两 Job 天然并行隔离、各自 junit/rc 诚实判定独立）。备选「CLI 塞进 python 镜像跑」被否：runner-node 镜像已供给并被 check 检查，正确闭环是消费它。

3. **CLI junit 通路**：Job 直调 `npm run build && node --test --test-reporter=junit --test-reporter-destination=/out/junit.xml test/*.test.mjs`——node 26 原生 junit reporter；不透传 `npm test`（它不带 reporter 参数），glob 与 package.json 的枚举文件集等价；package.json 零改动。

4. **`rc=2` = 依赖安装失败语义**：CLI Job 先 `npm ci` pre-flight，失败写 `runner rc=2` 并跳过测试；`verb_test` 判 `rc=2` → `status=not_executed` + reason（目标机出网/npm registry），区别于 rc=1（被测行为失败 → fail）。依据：依赖安装是**被测前置**不是被测行为，环境缺口按 AGENTS-deploy 口径记 not_executed，[禁止] 回退执行机本地跑。python Job 的依赖（pytest）已烘在镜像内，无需同语义。

5. **契约测试挂 e2e 宿主侧 + 瘦身（对探索结论的两处修正）**：**挂载点修正（实施期硬事实）**——探索推荐扩 systest glob，但 runner 容器（python/node slim 基座，仅 work/out/ssh 三个 hostPath）无 kubectl，而 `entry-contract.test.sh` 全部断言依赖 kubectl，容器内必败 → systest glob **不扩**，改为 e2e 演练（宿主侧 bash 驱动）末步调用 `deploy/tests/entry-contract.test.sh`，以 `AM_CONTRACT_GUARD=1` 环境变量防递归（契约测试 (6) 置位后调 e2e，e2e 检测到即跳过契约步）；契约测试 cleanup 扩删自身证据沙箱 `dev-notes/test-reports/${BRANCH}/`（branch=contract-<ts> 一次性唯一值，case 守卫防 DEPLOY_TEST_BRANCH 覆盖场景误删真实证据面）。**瘦身（对探索结论的成本修正）** = 删 (4)（unit 重执行块——完整 pytest 在链内重跑与真实 unit 层证据完全重复；「unit 不依赖 up 自举」的语义由真实链路天然覆盖——qualify 每轮 unit 先于 build/up 执行，ns 由前轮 e2e recycle 后必然不存在）；**保 (6)** 并把断言归位为 `latest/e2e/summary.json`——探索时按「e2e 演练分钟级」误判建议同删，重估后演练六步全是快动词（秒级），保留它 = 缺陷 ① 每轮免费回归。测试头部场景注释同步。

6. **skip_specs**：spec 机制已退役（AGENTS.md §六.9），本 change 纯实现修复 + 测试接线，无规格级行为变更。

7. **CLI 存量缺陷修复（qualify 运行时人判扩面）**：CLI 套件首次入链（本 change 的直接效果）即暴露存量缺陷——`cli/test/cli.test.mjs:616` 失败：update 流程 `readRegistry()` 先于 `preflightRegistry()`，HOME 路径含文件组件（ENOTDIR）时读登记先炸「读取安装登记表失败」，写前可写预检的「目录不可写」诊断永远轮不到（部署前拦截的安全性质实际满足，诊断误导）。修复 = `cli/src/commands.ts` 三处同源调用点（init / update 单项 / update --all）对调——preflight（幂等 mkdir + 试写探针）提前无副作用，行为变化仅为「更早失败 + 可行动诊断」。扩面经人拍板（原声明「不改 cli/」）；风险面：三处均为纯顺序对调，update 单项分支 `findInstall` 仍消费 read 结果，语义不变。

8. **运行时修复两则（qualify 全链验证驱动，均入口自身缺陷）**：① junit 求和双口径——实测 node --test junit reporter 产出 `<testsuites>` 直挂 `<testcase>`（无 testsuite 层），原「testsuite 子节点求和」回退根节点属性得 0 用例；evidence_emit 与 verb_test 判定改双口径（testsuite 存在走 pytest 属性求和，缺失退 testcase 子元素 failure/error/skipped 计数）。② ENTRY_PATH 绝对化——以相对路径调用入口时，加载段 `cd REPO_ROOT` 使 e2e 演练子调用 `bash ${ENTRY_PATH}`（相对名）在仓库根找不到脚本（rc=127）；脚本自身绝对化 ENTRY_PATH，调用方式不再敏感。两则均已随全链重跑出证（见 tasks 4.2）。

## Risks / Trade-offs

- [集群内 `npm ci` 出网失败] → Job 记 `not_executed` + reason，记账不阻断；出网直连已验证可达（机器面 PROXY_ENABLE=off 依据），master 轮 worktree 内 `npm ci` 亦成功过
- [node junit reporter 输出格式与求和逻辑不兼容] → **已证实并修复**：实测 reporter 产出 `<testsuites>` 下直挂 `<testcase>`（无 `<testsuite>` 层），原「testsuite 子节点求和」回退根节点属性得 0——evidence_emit 与 verb_test 判定已改为双口径（testsuite 存在走 pytest 属性求和；缺失退 testcase 子元素 failure/error/skipped 计数），随首轮全链验证修复（design 决策 2 风险的真值校验闭环）
- [契约测试与被测链路的 ns / 集群干扰] → 契约测试用 `contract-<ts>` 独立分支名派生独立 ns，trap cleanup 回收（含证据沙箱 rm + case 守卫）；经 e2e 末步**串行**执行，无并发窗口
- [unit 时长增加（cli Job npm ci + build 数分钟）] → Job 并行提交无依赖；e2e 演练 recycle 不触及 unit 证据；可接受
- [删 (4) 后「unit 自举」无独立契约断言] → 由真实 unit 层每轮覆盖（pipeline 偏序 unit 最先），记账于设计即闭

## Migration Plan

随本轮 qualify 全链验证一并落地：实现 → 目标机检出 → unit（andops/cli 双证据）/ systest（16 套件，glob 不扩）/ e2e（契约布局 + 宿主侧契约测试）逐层出证据 → 证据随分支提交。回滚 = revert 单个 fix 提交（入口脚本无状态、无数据迁移）。

## Open Questions

（无——探索轮人确认「本分支小 change 修、瘦身方向、记账不扩修面」；实施期一处修正（systest glob 不扩 → 契约测试挂 e2e 宿主侧）依据容器无 kubectl 的硬事实，沿「失败即证据」口径落在容器内必败的客观约束上，已回写本设计。）

**最后更新**：2026-10-25
**版本**：1.0
