# Proposal

## Why

2026-10-22 myagent 两分支 admit 合并后 recycle 被跳过（执行机当日无 POSIX shell），移交 and-env-tidy 兜底时暴露部署域规范的结构性缺口：ns 派生规则变更（保留 `feature-` 段）后，旧规则物化的 2 个 ns（`myagent-align-ingress-addressing`、`myagent-build-test-image`）在现行契约下不可达——`recycle --branch` 按新规则派生不命中（幂等空转、静默未删），`recycle --ns` 的归属 token 落到 ns 名、与标注的分支名不符被归属断言拒绝（fail-closed）。

根因归规范侧（本会话对 myagent `deploy/deploy.sh` 与 `align-ns-derivation-rule` 归档 change 的代码走查核实；残留事实见 myagent 仓治理报告 adb12c2）：`norms/AGENTS-deploy.md` §三 回收契约只有单一派生形态，显式指认形态缺失；§四 把派生规则当**无状态政策**定义，缺「政策会物化对象、规则变更须迁移存量」的义务。时点式存量核查已被事故证伪（10-21 核查通过、10-22 仍产生残留——存量可由自带旧版入口的分支在变更后继续产生）。规范侧不补齐，同类孤儿将在每次派生规则变更中重现。

## What Changes

仅修改 `norms/AGENTS-deploy.md` 一个文件（修宪程序：`AGENTS-openspec.md` §一自指闭环）：

- §三：recycle 契约增加**显式指认形态** `recycle --env <活跃环境> --ns <ns> --branch <分支>`——目标与归属来源成对显式给出，归属断言以分支为准，幂等语义与派生形态一致；定位为存量/迁移回收的合法执行手段（[必须] 提供的契约动词形态，不是可选实现）
- §四：新增**造态政策迁移义务**——派生规则在每次部署时物化为对象（ns / 镜像 tag / host）；凡变更派生规则的 change，[必须] 携带存量迁移任务（经入口指认能力枚举旧规则物化的存量对象，逐一回收或明确保留并记录处置决定）；[禁止] 以变更时点的一次性核查替代
- §八：增一行指针——主回收/兜底遇「派生不命中但存量在」时经 §三 显式指认形态回收，义务权威在 §四（只指针、不复述）
- 元数据：版本 3.3 → 3.4、最后更新日期

## Capabilities

### New Capabilities

（无——本 change 为规范文档变更，无 spec 级行为变更；规范内容变更 [必须] 走 skip_specs，依据 `AGENTS-openspec.md` §一、`AGENTS.md` §六.9）

### Modified Capabilities

（无——同上；`.openspec.yaml` 置 `skip_specs: true`）

## Impact

- 改动面：仅 `norms/AGENTS-deploy.md`（含元数据），无代码、无 skill 文件改动
- skill 侧零改动：`and-env-tidy` / `and-feature-admit` / `and-feature-qualify` 各 references 引用的 `recycle --branch` 形态仍为真（主题单一权威在规范，`AGENTS.md` §六.7）；skill 侧「自愈式兜底」为已知非目标
- 下游项目对齐：显式指认形态在 myagent `deploy/deploy.sh` 已存在（组合旗标），其钉死与文档化属 myagent 仓自身 change，不在本 change 范围
- 检查器：`skills/_shared/tests/check_norms.py` 与 `check_skill_contracts.py` 现行检查项不受影响，任务中全量重跑验证
