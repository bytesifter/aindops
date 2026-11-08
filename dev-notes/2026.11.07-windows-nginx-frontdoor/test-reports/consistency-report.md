# change↔代码一致性核对报告：windows-nginx-frontdoor

**结论字段：可复核 CRITICAL 数：0**

- 核对档位（profile）：`delivery`
- 核对对象：`windows-nginx-frontdoor`（merge master 后；complete 26/26）
- 核对方式：openspec-verify-change 三维核对（只读）；本报告 [禁止] 作为 and-feature-admit G3 输入
- 核对时点树：`feature/windows-nginx-frontdoor`，与 `master` 差分 `0 behind / 3 ahead`

> 说明：本 change 的「实现」分两半——**仓内产物**（change 三件套 + 迭代三方案 + 运行手册，已入库）与
> **宿主机状态**（`nginx.conf`、NSSM 服务注册、portproxy 删除、日志目录，按 design 约定不入库）。
> 后者无法用 git diff 复现，故 Correctness / Design Adherence 以只读宿主探测（`Get-Service` /
> `netstat` / `netsh` / `Select-String nginx.conf` / 真实请求）作为实现证据，逐项标注探测时点。

## Completeness

| 检查 | 结果 |
|------|------|
| Task Completion | **通过**——26/26 任务全部 `- [x]`；`openspec instructions apply` 返回 `state=all_done`、`remaining=0` |
| Spec Coverage | **不适用**——`skip_specs: true`（`.openspec.yaml` 显式声明；`openspec validate` 返回 valid 并提示「zero deltas accepted」，与 AGENTS.md §六.9「openspec 只作变更工作台、不设 specs」一致） |

## Correctness

| 检查 | 结果 |
|------|------|
| Requirement Implementation Mapping | **不适用**——无 delta specs（skip_specs）；需求实现映射改经 Coherence 的 proposal/design 对照与迭代三方案互引承载 |
| Scenario Coverage | **不适用**——同上 |

## Coherence

**Impact 对照：通过**——proposal「Impact」列的是宿主网络 / 宿主配置 / NSSM 依赖 / 宿主日志目录 / 运维语义，
这些按 design 与 R-1..R-8 的「产物不入库」约定**本就不应出现在 git diff**。仓内实际改动（`git diff master...HEAD --name-status`）为 8 个文件、全部新增：

| 类别 | 文件 | 与声明的关系 |
|------|------|--------------|
| change 产物 | `openspec/changes/windows-nginx-frontdoor/{.openspec.yaml,proposal.md,design.md,tasks.md}` | proposal/design 本体 |
| 迭代三方案 | `dev-notes/{requirements,proposals,test-plans}/windows-nginx-frontdoor/README.md` | 准出门禁补课，R 项 / D 项 / 表态的迭代层权威 |
| 运行手册 | `docs/user-guide/windows-nginx-frontdoor.md` | proposal「运维语义」与 R-8 的落地载体 |

`skills/`、`skills/_shared/`、`cli/`、`deploy/`、`openspec/specs/` 零改动——与 proposal「不改变 andops 仓内任何能力行为语义」「不影响前端代码」以及 Non-Goals「不改 mynewapi/new-api」一致。

**Design Adherence：通过**——design D1–D8 逐项对照实现（宿主证据为 2026-11-07 只读探测）：

| 决策 | 实现证据 | 判定 |
|------|---------|------|
| D1 七层 nginx 取代 portproxy | `netsh interface portproxy show v4tov4` 输出为空；`netstat -ano -p tcp` 见 `0.0.0.0:80` 由 pid 29356（nginx）持有；`nginx.conf:45` `listen 80`、`:51` `proxy_pass http://192.168.56.101:80` | 一致 |
| D2 `server_name _` + `map` 泛化 | `nginx.conf:38` `map $host $upstream_host`；实测 `.31.4` 域名 `GET /api/status` = 200，显式 `Host: .56.101` = 200，`Host: foo.invalid` = 404（透传 / 归一化 / 未知三分支均命中） | 一致 |
| D3 NSSM 服务包装 | `Get-Service nginx` = `Running` / `Automatic`；NSSM 参数由手册 §3 与 `tasks.md` 3.1/3.2 记录；`AppExit Default Restart` 已设 | 一致 |
| D4 日志与 pid 全外置 | `nginx.conf:7` `pid C:/Users/nixgn/Downloads/logs/nginx.pid`、`:8` `error_log ...`、`:30` `access_log ...`；`access.log` / `error.log` / `nginx.pid` / `service-stdout.log` / `service-stderr.log` 五件全部存在 | 一致 |
| D5 SSE 对齐 ingress | `nginx.conf:48` `client_max_body_size 32m`、`:64` `proxy_buffering off`、`:65` `proxy_request_buffering off`、`:68` `proxy_read_timeout 3600s`、`:69` `proxy_send_timeout 3600s`、`:70` `send_timeout 3600s`；`gzip on` 零出现；WS 升级 `map`/`Upgrade`/`Connection` 齐备（`:32`,`:60`,`:61`） | 一致 |
| D6 边缘 XFF 覆盖 | `nginx.conf:57` `proxy_set_header X-Forwarded-For $remote_addr`（覆盖非追加）；`:55` `X-Real-IP`、`:58` `X-Forwarded-Proto`、`:59` `X-Forwarded-Host`；`access.log` 行含 `xff=192.168.31.4 incoming_xff=-` | 一致 |
| D7 切换顺序 | `tasks.md` 4.1（删 portproxy）先于 4.2（启动服务）；2.2 记录临时端口预校验与真实 `-t` 两段；手册 §6 固化回滚命令（按用户指示不演练） | 一致 |
| D8 验收与手册 | 手册 `docs/user-guide/windows-nginx-frontdoor.md` 8 节齐备（位置 / 路径 / 操作 / 日志字段 / XFF 语义 / 端口回滚 / 轮转待办 / 日常检查）；`tasks.md` 5.1–5.8 逐条留证 | 一致 |

**迭代三方案与 change 互引：通过**——`dev-notes/requirements/windows-nginx-frontdoor/README.md` R-1..R-8 逐条对应 `tasks.md` §2/§4/§5；`proposals/README.md` D1–D8 与 `design.md` Decisions 同构且注明「两层冲突以迭代层为准」；`test-plans/README.md` 的 `test-stances` 三层 `not_needed` 均有非空理由，并把 `static` 声明为独立于表态的强制项。`worktree_merge_check.py` 复核 `docs_triad` 四项 `ok`、`cross_refs: ok`。

**Code Pattern Consistency：通过**——三方案沿用 `dev-notes/{requirements,proposals,test-plans}/<change>/README.md` 既有结构（需求表格 + 非目标 + 引用关系 + 尾注元数据）；运行手册与 `docs/user-guide/` 同类文件风格一致（表格化组成、分节命令块、尾注「最后更新 / 版本」）；change 产物遵循 `openspec/changes/` 默认 schema。

## finding 清单

- CRITICAL：（无）
- WARNING：（无）
- SUGGESTION：
  - SUGGESTION-1：`tasks.md` §6 编号缺 6.2（6.1 直接跳 6.3），且小节标题仍写作「运维文档与回滚演练」，与用户「不需要回滚演练」的指令字面冲突（实际任务只有 6.1 写回滚命令、6.3 记轮转待办，无演练任务）。属表述残留，不影响任何判据，归档前可顺手改标题为「运维文档与回滚命令」并重排编号。
  - SUGGESTION-2：`proposal.md:34` 称 NSSM「经 `choco` 或 `winget` 安装」，而 `design.md` D3 实施说明已记录 choco 因失效代理 `127.0.0.1:10809` 不可用、改为直连下载 2.24 置于 `C:\Users\nixgn\Downloads\tools\nssm.exe`；proposal 未回注该实施修正。属同一事实的两处不同口径，design 为准，非实质冲突。

**最后更新**：2026-11-07
**版本**：1.0
