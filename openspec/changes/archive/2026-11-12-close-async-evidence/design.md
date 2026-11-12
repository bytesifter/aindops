# Design：close-async-evidence

## Context

- 异步动词族已落地（`test --async` / `wait` / `test --collect`）：提交即返、一次性域 `tmp/andops/<ns>/<job>`、`.handle` 认领锚、`job_poll` 以 Job conditions 判终态（`deploy/deploy.sh:625-692`）。
- 同步路径是当前唯一「诚实」的判定实现：五关（rc.txt → junit → 用例数 → failures/errors → systest suites）内联在 `verb_test`（`deploy/deploy.sh:903-953`），并调 `evidence_emit` 落双文件（`:342-404`）。
- 容器脚本一律 `exit 0`，只把 runner 结果写入 `rc.txt`（`:522-523` 等）；因此 Job `Complete` 只表达「命令跑完」，**不表达用例通过**。这是既有设计（判定权威在 §3.3），不是本 change 要改的。
- 门禁 G3 的寻址形态是 `latest/<层>/<单位>/summary.json`（`skills/_shared/worktree_merge_check.py:950-988`）；无 `summary.json` 即整层 `missing`，按未兑现阻断（`:1103-1120`）。
- e2e 层只允许同步形态；其六步以字符串拼装（`:955-972`），`--env` 值在所有动词里目前只被 `shift`、不被消费，但契约仍要求 `recycle --env <活跃环境>`。
- 契约测试（`deploy/tests/entry-contract.test.sh`）已覆盖 collect / wait 的**形态**，但断言面停在「文件搬到了」，尚未覆盖「判定与字段」。
- 行为契约归属：入口动词见 `norms/AGENTS-deploy.md` §三与 `deploy/README.md`；证据形状见 `norms/AGENTS-test.md` §3.2。本 change `skip_specs: true`，不建 spec delta。

## Goals / Non-Goals

**Goals：**

- 异步证据**可被 G3 按指纹寻址**，且与同步证据同形（`summary.json` + `report.md` + `runs/` 留档）。
- `wait` 不再能把已观测到的 runner 失败报成成功；同时保持「Job 生命周期」词汇不变。
- e2e 按标准文本（不带 `--env`）即可跑通，且多环境时快速失败而不是猜。
- 判定只有一份实现：同步与 collect 不出现两套判定。

**Non-Goals：**

- 不改容器退出模型（不让容器 `exit ${rc}`）；不改 Job conditions 作为「终态权威」的地位。
- 不支持 `test --async --layer static`（规范与实现现有不一致，另立；本 change 不改 collect 的 layer 白名单）。
- 不修 `check --env <env> --json` 的参数顺序问题（另立登记）。
- 不动 F-19 迁面残留、不动 G3 的 `counts` 键族。
- 不新增动词、不改变证据落点路径、不改变同步路径的 pass/fail 语义（仅修正聚合污染）。

## Decisions

### D1 收证即派生：判定实现收敛到 `derive_verdict`

```
derive_verdict(outdir, job_terminal) -> status / reason / counts_json
  1 rc.txt 缺失或空        -> fail（Job 未跑完命令）
  2 runner rc = 2          -> not_executed（依赖安装前置失败）
  3 junit 缺失             -> fail
  4 用例数 = 0             -> fail
  5 failures/errors > 0    -> fail
  6 systest 且 suites.rc 有失败 -> fail（cases/passed/failed 用套件计数覆盖）
  7 其余                   -> pass
```

- **同步与 collect 共用**该函数；`job_terminal` 为「本 Job 终态是否失败」（同步取 `job_run` 返回值，collect 取 `job_poll` 的 rc）。**否决**在 collect 里复制一份五关：两套判定必然漂移，且 5 关本身就是「诚实判定」的唯一语义。
- **collect 流程**：句柄校验（格式 + layer ∈ unit|systest）→ 终态确认（Complete / Failed 均可）→ **指纹校验**（句柄 `fp8` 与当前树指纹前 8 位一致，否则 `die`）→ `derive_verdict` → `evidence_emit`（`latest/<层>/<单位>/` 双文件；`runs/<ts>-<fp7>/<层>/<单位>/` 归档 junit / rc.txt / suites.*）→ 移除认领行 → 清一次性域。
- `latest/` **只留双文件**；停止 `cp -R` 裸文件（现状会残留旧 rc.txt/junit 并被下轮覆盖）。`carrier` 从 `test_units_for <layer>` 按单位查；退化单位（`_project`）按 §3.2 省略字段。
- **指纹校验**：收证时刻树已变 → 证据与被执行树不对应，显式失败比静默采信便宜。**否决**「只信句柄 fp8、不再算当前树」：句柄是提交时的，无法发现「提交后树被改」。
- 证据形态对齐：`latest/` 双文件、`runs/` 留档（`norms/AGENTS-test.md` §3.2、`docs/architecture/data.md` §4）。**否决**「让 G3 兼容裸文件 / 兼容无 summary」：门禁追 producer 缺陷会把错误布局合法化（此前 `fix-entry-test-contract` 已立过同款判据）。

**同函数修正（聚合污染）**：`rc` 在 `verb_test` 里是「本层是否已有失败」的聚合变量，却被用于**单单位**判定（`:931`）——前一个单位失败后，后续通过的单位也会被判 `fail`。改为单单位只看本 Job 事实（`job_terminal` + rc.txt），聚合只在循环末用 `any_fail`。这是抽函数时顺手必须修的逻辑，不额外扩 scope。

### D2 wait 的事实面：`runner_rc` + 退出码不掩盖失败

```
终态时：runner_rc = 读 <domain>/rc.txt 的 "runner rc=N"（缺失则 null）
JSON：{phase, rc, runner_rc, reason}
退出码：
  Complete 且 (runner_rc 缺失 或 =0) -> 0
  Complete 且 runner_rc != 0        -> 1，reason="runner rc=N（判定以 collect 证据为准）"
  Failed                             -> 1（含 Job 首要 reason）
  timeout / burst                    -> 2 / 3（不变）
```

- 规范同步写死：`wait` 的 `rc` 是**生命周期词汇**；`rc=0` 表示「Job 完成且未观测到失败事实」；**判定唯一输入仍是 collect 后的 `summary.json`**（`norms/AGENTS-deploy.md` §三、§3.3）。
- **否决**「容器 `exit ${rc}`」：把「Job 失败」与「用例失败」绑定，Failed 的 reason 由 k8s 决定、不可控，同步路径连带变化，且仍替代不了 collect 的计数派生。
- **否决**「wait 的 `rc` 一律改读 runner rc」：会与 timeout / burst 词汇混淆，等于把等待器变成判定器。
- **否决**「只加 `runner_rc`、退出码不变」：F-20 的失真场景就是「消费方只信退出码」，加字段不能阻止假绿。

### D3 e2e env 解析与数组传参

- env 解析链：`--env` > `deploy/envs/` 下唯一 `*.env`（排除 `example.env` / `*.local.env` / `*.secrets.env`，与 `and-env-ready` 的扫描口径一致）> `die`（列出可选环境）；解析后校验 `deploy/envs/<env>.env` 存在。
- 步骤改为 `run_step up --env "$envname" --branch "$BRANCH"`（数组传参）；`--env` 保留在命令里（`recycle --env <活跃环境>` 是契约的一部分），空值不再改变参数结构。
- 标准 §六 e2e 行补 `--env <活跃环境>`，与同节 `check --env ...` 对齐；入口缺省作为体验兜底，不作为契约替代。
- **否决**「缺省写死 `test`」：多环境项目会静默跑错环境。
- **否决**「把 `--env` 从步骤里删掉」：与 `recycle --env <活跃环境>` 契约冲突，多环境时还要再修一次。

### D4 契约测试与 skill 接线

- **契约测试**（离线桩）：
  - `(11-a)` 升级：断言 `summary.json` 六字段、`report.md`、`runs/` 归档、`latest/` 无裸文件、认领行移除、域已清；
  - `(11-e)` 失败收证：域内 `rc.txt=1` → collect 出 `status=fail`；`rc=2` → `not_executed` + reason；
  - `(11-f)` 指纹拒绝：句柄 `fp8` 与当前树不符 → 非零退出、报错含「指纹」；
  - `(10-f)` wait：Complete + `rc.txt=1` → 退出 1、JSON `runner_rc=1`；域内无 `rc.txt` → 仍 0；
  - 新增 e2e env 组：无 `--env` + 唯一 env → 六步全跑；多 env 无 `--env` → 快速失败；env 文件不存在 → 快速失败；
  - 同步回归：两单位「先败后过」→ 第二个单位 `summary.status=pass`。
- **skill 接线**：`and-feature-qualify` / `and-feature-admit` 的异步流程固化为 `--async` → `wait`（可多轮 burst）→ `collect` → 读 `summary.json`；Job 失败也要 collect（失败现场证据价值最高）；报告结论取证据字段，不取 wait 的 rc。
- **否决**「skill 仍以 wait rc 作为阶段结论」：与本 change 的规范修订直接冲突。

### D5 规范与文档同步

- `norms/AGENTS-deploy.md` §三：`wait` 条目补 `runner_rc` 与退出码含义；`test --collect` 条目明确「收证即派生双文件 + `runs/` 留档 + 指纹校验」；证据形状只指针 `AGENTS-test.md` §3.2（不复述）。
- `deploy/README.md`：动词表同步（collect 派生、wait 事实面、e2e env 缺省）。
- `docs/roadmap.md` §7.1：F-01 / F-20 / F-03 状态 `待修` → `已派发(close-async-evidence)`，去向列改为本 change；表仍是状态快照，不参与门禁。
- 架构层不改：`docs/architecture/data.md` §4 已声明双文件与 `runs/` 留档，修复后即一致。技术方案层：`docs/technical/` 无部署域 topic，按 `norms/AGENTS-project.md` §6.3「常规修正允许显式标注该层不存在」显式标注。

## Risks / Trade-offs

- [wait 退出码在 `Complete + runner_rc≠0` 时由 0 变 1] → **BREAKING**（消费方语义升级）：本 change 内同步改两份 skill；改动只影响 feature 分支链路，无外部发布面。规范写死「判定只认 summary.json」避免二次误用。
- [collect 拒绝指纹不符] → 取证窗口需冻结（既有契约）：错误信息直指「指纹」，可重跑；不引入自动重试。
- [e2e 缺省 env 命中错误环境] → 仅「唯一 `*.env`」自动取；多环境必须显式，否则列清单失败。
- [同步 reason 文本因去聚合而变] → 回归断言同步更新；不改变 pass/fail 结论。
- [collect 派生依赖域文件完整性] → Job Failed 且文件缺失时如实判 `fail`（rc.txt 缺失 / junit 缺失），不静默放行。
- [契约测试桩与真机差异] → 离线覆盖形态与判定；真机双轮（绿 / 红各一次）+ G3 寻址作为外部效度。

## Migration Plan

1. 契约测试先红（collect 双文件、wait `runner_rc`、e2e env、同步「先败后过」）。
2. 抽 `derive_verdict` + 去聚合污染（同步路径行为回归先行）。
3. collect 派生 / 归档 / 指纹校验落地。
4. wait 读 `rc.txt` + JSON / 退出码 + 规范 §三。
5. e2e env 解析 + 数组步骤 + 标准 §六。
6. 两份 skill 补 collect 步骤；README 与 roadmap 同步。
7. 离线全量 + 真机双轮 + G3 指纹寻址验证。

回滚：本 change 只动 feature 分支；若真实回归发现 `wait` 退出码破坏既有消费，回退 D2 的退出码映射（保留 `runner_rc`）即可局部回滚，collect 派生与 e2e 修复不受影响。

## Open Questions

- 无（`static --async` 与 `check --env` 顺序已列为 Non-Goals，另立登记）。
