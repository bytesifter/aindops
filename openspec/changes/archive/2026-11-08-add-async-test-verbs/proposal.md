# Proposal：add-async-test-verbs

## Why

agent / skill 驱动链路被 `test` 的**同步阻塞语义**卡死：现行 `test` 动词提交 Job 后必须挂一条 ssh 长连接烧满整个测试墙钟才能拿到结论，这条链路在真实使用中持续产生代价——2026-11-07 盲区盘点量化：48 个自造轮询脚本、sleep 轮询累计 476min、单机最长 1809min 阻塞观察；同步 `build` p90 422s 同样占满驱动会话。同时 `norms/AGENTS-deploy.md` §3.1 的长动作可观测义务对 `test` 设有豁免面（L109「测试框架自带过程输出」），该豁免理由在 agent 驱动形态下不成立——同步 `test` 执行期恰恰全静默，豁免面沦为盲区。在途 change `fix-deploy-wait-predicate` 已修同步路径的失败出口（早失败义务，§3.3），本 change 修**驱动形态**：测试提交与等待解耦，异步化。

## What Changes

- 入口新增 **`test --async`**（异步提交）：装配并提交测试 Job 后立即返回，stdout 输出**确定性句柄** `andops-<layer>-<unit>-<fp8>`（`fp8` = 代码指纹前 8 位 hex，并发安全组件——防止老等待者被同名替换 Job 张冠李戴）；Job 装配复用现行 `job_run` 载体声明，`/out` 一次性域从 `tmp/andops/<job>` 改为**嵌套进 ns**：`tmp/andops/<ns>/<job>`（消歧继承 ns_derive，机器全局路径不再裸奔）。
- 入口新增 **`wait --job <句柄> [--max-wait N] [--timeout S] [--json]`**（burst 式等待）：单次调用轮询至多 `--max-wait` 秒，执行期向 stderr 输出 k8s 事件脉搏（保留日志回放补断连缺口）与空闲合成心跳（纯事件回显在大镜像慢拉取时会静默，违反 §3.1 全静默禁令）；判定权威 = Job conditions（§3.3 纪律：事件只当脉搏与 reason 文本，不构成判定）；kubectl 查询失败是观测中断而非对象失败，不早失败、以心跳续报至 `--timeout`。退出码词汇：`0`=complete、`1`=failed（含 reason）、`2`=timeout、`3`=burst 到期仍在跑（非错误，是节拍——消费方转述脉搏后驱动下一轮）。
- 入口新增 **`test --collect --job <句柄>`**（收证）：等待完成后收集证据至 `latest/`，移除 `.handle` 认领锚本句柄行，收证即清一次性域（用后即清，§五）。
- **`recycle` 顺带 GC 一次性域**：删 ns 时连带 `rm -rf tmp/andops/<ns>/`（ns 与一次性域同生共死）。
- **规范立法**（本仓宪法 §六.9，skip_specs）：`norms/AGENTS-deploy.md` §三 动词表增补 `wait` 与 `test` 异步形态（`--async` / `--collect`）、§3.1 test 豁免面退役（异步形态下事件脉搏即心跳，豁免理由消失、义务回归）；`norms/agents-defaults.yaml` 增 `deploy.pulse_interval` / `deploy.burst_wait` 默认值（可迭代默认值分离，§六.5）。
- **契约测试**：`deploy/tests/entry-contract.test.sh` 沿用既有假 kubectl / 假 curl 桩模式新增异步动词场景组（离线确定性）。
- `deploy/README.md` 动词表同步（入口契约文档）。
- 无 **BREAKING**：`test` 同步形态外部契约不变（动词集合、退出码、证据形状均不动），异步形态纯增量；e2e 演练与既有消费方不受扰。

## Capabilities

### New Capabilities

（无——本仓按宪法 §六.9 不设能力 spec，本 change 声明 `skip_specs: true`。）

### Modified Capabilities

（无——规范立法落 `norms/`，不产生 spec 层变化。）

## Impact

- 文件清单：`deploy/deploy.sh`（`verb_test` 增 `--async` / `--collect` 形态、新增 `verb_wait`、`job_run` 拆提交/等待两段、`JOB_OUT` 嵌套 ns、`recycle` 增一次性域 GC）、`deploy/tests/entry-contract.test.sh`（异步动词场景组）、`norms/AGENTS-deploy.md`（§三 动词表 + §3.1 豁免面退役）、`norms/agents-defaults.yaml`（两个新键）、`deploy/README.md`（动词表）；`deploy/` 声明面（`project.yaml` / `envs/`）不动。
- **合并顺序依赖**：在途 change `fix-deploy-wait-predicate`（分支 `feature/fix-deploy-wait-predicate`，qualify 全绿、未并 master）与本 change 均触 `job_run` 区域——**它先准入**，本 change 合入 master 时同区冲突以双方取齐解决；本 change 不重复其范围（谓词改的是同步等待的失败出口，本 change 加的是异步动词族，语义互补）。
- 上游确认（`norms/AGENTS-project.md` §6.3）：上游判据 = `norms/AGENTS-deploy.md` §3.1（豁免面退役的立法对象）+ §3.3（判定权威纪律）+ §四（ns 派生与身份）；愿景（`docs/roadmap.md`）与架构（`docs/architecture/`）不受影响，无同步义务；技术方案层按迭代三方案义务（`norms/AGENTS-docs.md` §1.8）随本迭代建立 `dev-notes/proposals/add-async-test-verbs/`（requirements / proposals / test-plans，任务落 tasks.md）。
- 行为影响：同步 `test` 不变；异步路径纯新增（新句柄命名空间、新退出码词汇仅属新动词）；`/out` 路径变更只影响异步 Job（同步路径 `job_run` 不在本 change 内改，其存量路径随谓词 change 的行为保持）。依赖目标机既有 kubectl 与 bash 内建能力，无新增依赖（执行机薄基线约束不受影响）。
- 范围外（显式排除，另立下游 change / 各自承接）：① skill 侧驱动形态——`skills/and-feature-qualify/references/verify-standards.md` 的 burst 循环改造不在本 change；② myagent 等目标项目对异步动词的采纳，各项目自行承接；③ e2e 演练保持同步不动。
