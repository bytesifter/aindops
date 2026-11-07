# Design：add-async-test-verbs

## Context

现行 `test` 动词经 `job_run` 提交 Job 后**同步等待终态**（`fix-deploy-wait-predicate` 已在途把等待谓词改为「任一终态早返回」，未并 master），驱动方必须挂长连接烧满测试墙钟；`/out` 一次性域为机器全局路径 `tmp/andops/<job>`（deploy.sh L517），无归属消歧。约束：`norms/AGENTS-deploy.md` §3.1（长动作可观测、全静默禁令、test 豁免面）、§3.3（判定权威 = 真实终态、事件不当判定、观测中断语义）、§四（ns 派生与消歧规则）、§五（一次性域用后即清）；执行机薄基线（[禁止] 本地项目工具链，只能用目标机既有 kubectl 与 bash 内建）。动机与量化证据见 proposal.md Why。

## Goals / Non-Goals

**Goals:**

- 测试的**提交 / 等待 / 收证**三段解耦：驱动会话不再被单次测试长占，等待期可持续产出脉搏。
- 等待期**跨缝可观测**：事件脉搏 + 空闲心跳，消费方每轮 burst 后有可转述的一行摘要（§3.1 义务结构上可满足）。
- 句柄**并发正确**：老等待者永不被同名替换 Job 张冠李戴。
- 一次性域**继承 ns 归属**：路径可消歧、可整体回收。
- 同步路径零扰动：既有 `test` / e2e 演练 / 既有消费方不受扰。

**Non-Goals:**

- skill 侧驱动形态改造（verify-standards burst 循环）——下游另立 change。
- myagent 等目标项目采纳——各自承接。
- e2e 演练异步化——保持同步。
- 同步 `job_run` 行为改造——谓词 change 已认领，本 change 只拆内部函数复用底座。
- 事件驱动 / watch 作为等待机制——§3.3 非目标，本设计明确弃用（见 D3）。

## Decisions

### D1 句柄：`andops-<layer>-<unit>-<fp8>`，不带分支段

- **分支身份不进句柄**：ns 已承载分支作用域（§四 ns_derive：归一后 >63 取前 54 位 + 8 位哈希，两分支撞 ns 需前 54 字符相同且全名哈希前 8 位相同，概率可忽略）；Job 名只需 ns 内唯一，无需再携带分支。备选「句柄含 branch24 截断段」被否——截断碰撞面（前缀 24 重叠 × 同指纹）恰是自造弱点，且名字膨胀使 unit 预算从 39 字符缩到 14。
- **`fp8` 保留且角色改判**：代码指纹前 8 位 hex 不是消歧件，是**并发安全件**——同分支同单位两次提交（agent 改码重跑）产生两个独立 Job；若无 fp，同名替换会让老等待者的判定来自新 Job（错误证据进门禁，比孤儿句柄严重）。fp 计算沿用 `fingerprint` 既有实现。
- **预算**：定长开销 25 字符（`andops-` 7 + `-<fp8>` 9 + 两个连字符），Job 名上限 63 → unit 可容纳 ≤ 39 字符（既有最长被测单位 12 字符，余量充足）。
- **覆盖层**：unit / systest / static 三层均产句柄；e2e 保持同步（proposal 范围外）。

### D2 wait 语义：判定权威 conditions，rc 词汇 0/1/2/3

- **参数面与句柄定位**：`wait --job <句柄> [--branch <分支>] [--max-wait N] [--timeout S] [--json]`——句柄不含 ns 段（D1），ns 由 `--branch` 派生（缺省当前分支，与入口全动词惯例一致）；wait 经派生 ns 校验句柄归属。**判定权威 = Job conditions**（§3.3 纪律）：`Complete` → rc 0；`Failed` → rc 1 且输出含 reason（事件/condition reason 只作文本，不构成判定——沿用谓词 change 的 D2 禁令）；`--timeout` 用尽 → rc 2；单次 burst（`--max-wait`，默认值 `deploy.burst_wait`）到期仍在跑 → **rc 3，非错误而是节拍**，消费方转述脉搏后驱动下一轮 burst。
- **观测中断 ≠ 对象失败**：kubectl 查询失败（apiserver 不可达）只是「读不到」，按 §3.3 [禁止] 据此早失败——以心跳续报中断（含连续失败次数），直到 `--timeout` 认负。备选「连续 N 次查询失败即失败返回」被否：违反 §3.3「线索缺失 [禁止] 改变判定结果与超时兜底」。
- **`--json`**：结构化输出终态与就绪度信息（complete 时含 Job counts），供消费方机器消费；脉搏仍走 stderr，stdout 不承载进度。

### D3 脉冲源：轮询事件回放，弃 watch

- **k8s events 是保留日志不是流**（默认 eventTTL 1h 内可回查）：每次轮询拉全量事件列表、按时间戳去重——断连期间的脉搏缺口在重连后首轮补齐。`kubectl get --watch` 被否：流式断连即丢，且把 wait 变回长连接形态，与本 change 的 burst 短连接驱动模式（抖动免疫，见 Risks）相抵触。
- **轮询而非 watch 也让 wait 天然无服务端状态**：不 spawn 后台进程、不在目标机留驻留物——客户端死掉零损失，同句柄重调即恢复。

### D4 心跳：空闲合成 + 中断诚实上报

- **空闲合成心跳**：大镜像慢盘拉取可连续数分钟零事件，纯事件回显会静默违反 §3.1 全静默禁令——wait 在无新事件时按 `deploy.pulse_interval` 合成心跳行（`-- phase=<phase> elapsed=<s> (无新事件) --`）。§3.1 test 豁免面随之退役（立法见 D7）：异步形态下事件脉搏即心跳，豁免理由消失、义务回归。
- **中断心跳**：kubectl 查询失败时合成中断行（`-- 查询失败(第N次): <原因> 继续轮询 --`），中断可观测且不冒充终态。

### D5 脉冲源双腿匹配（已钉死——spike 结论见 `dev-notes/analysis/add-async-test-verbs/pulse-selector-spike.md`）

- **坑（已实证）**：`--field-selector involvedObject.name=<job>` 只抓 **Job 级**事件；Pulling / Pulled / Started 等最有价值的脉搏是 **Pod 级**事件，其 `involvedObject.name` 为 `<job>-<随机后缀>`。真机对照（115，k8s v1.37）：单腿 A 形态在成功/失败两轮均丢掉 5/7 事件。
- **双腿（形态已钉死）**：**B2 = ns 全量事件拉取 + 客户端前缀过滤（`<job>-` 带尾连字符）**。理由：field-selector 不支持前缀通配；「逐 Pod field-selector」（B1）需 N+1 次 kubectl 往返，B2 恒 2 次；ns 是分支作用域、事件量小，客户端过滤成本可忽略。B1/B2 数据已实证等价；前缀隔离已实证（尾连字符 + fp8 定长 hex 保证句柄互不前缀包含）。
- **时序纪律（spike 实测）**：Pod 级脉搏即时（0–3s）、Job 级终态事件滞后（~6s）、conditions 判定权威（~7s 可判）——脉搏与判定分离在真机时序上成立；失败形态 Pod 级无 BackOff 事件（restartPolicy: Never），失败语义以 conditions 为准。`FailureTarget` condition（早于 `Failed` 锁定 reason）可作 job_poll 辅助提前失败信号。
- spike 原计划「burst 重入语义收敛 Pod 枚举竞态」随 B2 形态自然消解（无 Pod 枚举步骤）。

### D6 一次性域嵌套 ns + GC 挂点

- **路径**：`tmp/andops/<ns>/<job>`（备选「路径含 branch24」被否，理由同 D1——继承 ns_derive 消歧，不另造截断碰撞面）。异步 Job 的 hostPath 卷挂此路径。
- **认领锚（`.handle`，逐行句柄集合）**：认领行在**提交成功后**写入 `latest/<layer>/<unit>/.handle`（一行一个句柄）——孤儿清扫的判定面；`collect` 收证后移除本句柄行。防重收由「一次性域已清」承担（重复 collect 时域已不在，显式报错）。认领行残留无害且有限（ns 回收后域已不存在，清扫面自然收敛），不设主动修剪——避免与「提交后域尚未物化」的竞态。
- **GC 两挂点**：① `recycle` 删 ns 时连带 `rm -rf tmp/andops/<ns>/`（ns 与一次性域同生共死，四步判据不变、GC 只在 ns 确认删除后执行）；② `test --async` 提交前可选清扫同 ns 内「终态且无认领行」的老句柄域（预算内、幂等）。认领行提交时写入使清扫竞态闭合：并发 waiter 的域在终态后、collect 前不会被后继提交误清——旧形态「单值锚 + collect 时写」存在 [终态 → 后继提交清扫 → collect 扑空] 窗口，已弃。
- **同步路径不动**：`job_run` 现行 `tmp/andops/<job>` 路径与清理语义保持现状（不在本 change 范围），旧路径无存量迁移义务——异步是新命名空间，无旧对象。

### D7 规范立法切面

- `norms/AGENTS-deploy.md` §三 动词表：增 `wait`（含 rc 词汇表）与 `test` 的 `--async` / `--collect` 形态条目；§3.1：test 豁免面退役——长动作集合扩为 `build` / `up` / `warm` / `test --async 等待期`（以脉搏与心跳满足义务），同步 `test` 表述同步修订。§3.3 不动（判定权威纪律已覆盖，异步只是其新实例）。
- `norms/agents-defaults.yaml`：`deploy.pulse_interval`（合成心跳间隔）与 `deploy.burst_wait`（单次 burst 默认时长）两新键，规范只引用不写死（§六.5）。

### D8 实现底座：`job_run` 拆三段，同步形态复用

- `job_run` 拆出 `job_submit`（装配 + 提交，返回句柄）、`job_poll`（读 conditions 单次判定）、`job_pulse`（事件脉搏取数与去重）；同步 `job_run` 改为 `job_submit + 循环(job_poll)` 组合，行为等价于谓词 change 后的现状（先准入者为准），异步动词族直接消费同一底座。提交即返要求 `job_submit` 不含任何等待段。
- `test --collect --job <句柄>`：校验句柄格式与 ns 归属 → 确认终态 → 收证据至 `latest/` → 移除认领锚本句柄行 → 清一次性域该 job 目录。无认领行的终态域视为孤儿（GC 对象，见 D6）。

### D9 契约测试：离线桩场景组

- 沿用 `deploy/tests/entry-contract.test.sh` 既有假 kubectl / 假 curl 桩模式（桩数据形态出处注释照旧），新增场景组：a `--async` 提交即返（断言 stdout 句柄格式、调用序列无等待段）；b wait 各 rc 分支（桩 conditions 四态）；c 空闲心跳（桩零事件 + 短 pulse_interval 缝，断言 stderr 心跳行）；d 观测中断不早失败（桩前 N 次报错，断言续报至超时 rc=2）；e collect 收讫与清理（断言认领行移除、job 域已清）。桩模式离线可跑，真机批跑归 qualify。

## Risks / Trade-offs

- [fp8 同分支同单位同指纹碰撞] → 提交时 k8s 对 ns 内重名 Job 显式报错（提交失败可见，不静默替换）；真实触发需逐字节同树（指纹全树计算，仅治理笔记目录例外），概率可忽略。
- [事件 TTL 1h 过后缺口不可回放] → 脉搏是可观测性辅助不是判定依据（D2），缺口只损失叙事不损判定；超长 Job（>1h）的等待以条件轮询为准，心跳持续。
- [双腿选择器形态] → 已钉死（组 0 spike，见 D5）：B2 形态（ns 全量 + 客户端前缀过滤）恒 2 次 kubectl 往返，前缀隔离已实证。
- [与 fix-deploy-wait-predicate 同区冲突] → 合并顺序依赖已在 proposal 声明（谓词先准入）；`job_run` 拆分以彼分支的实现为基底取齐。
- [rc=3 可能被消费方误解为错误] → 契约文档（deploy/README.md）与 norms 动词表双面写明 rc=3 是节拍非错误；`--json` 输出带 `phase` 字段消歧。
- [孤儿句柄域积累] → recycle ns GC（主）+ submit 前清扫（辅），两挂点幂等；并发清扫竞态已闭合（认领行提交时写入，见 D6）——并发 waiter 的域不会在终态后、collect 前被后继提交误清。

## Migration Plan

1. 合并顺序：`fix-deploy-wait-predicate` 先准入并 master → 本 change rebase 取齐 `job_run` 区域 → 实施。
2. 无存量迁移：异步句柄命名空间全新，旧一次性域路径随同步路径现状保持；norms 立法条目为新增/修订性表述，不产生后向债务（派生规则未变，句柄是新对象类型非旧对象改名）。
3. 回滚：异步动词为纯增量，回滚 = 还原入口文件与 norms 条目；同步路径行为不受实施影响，无回滚辐射面。

## Open Questions

- ~~双腿选择器的精确形态~~——已决（组 0 spike，见 D5）：B2 形态（ns 全量 + 客户端前缀过滤）。
- `--json` 输出的字段集（`phase` / `counts` 的确切键名）——实现任务中随桩数据定义一并钉死，契约面只约束「stdout 单对象 JSON、stderr 不承载进度」。
