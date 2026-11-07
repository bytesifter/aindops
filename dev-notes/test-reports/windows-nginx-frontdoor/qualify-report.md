# 验证报告 windows-nginx-frontdoor

- 时间：2026-11-07 20:16:00
- 分支：`feature/windows-nginx-frontdoor`
- 档位（profile）：`delivery`
- 验证标准版本：`references/verify-standards.md` 2.4
- 代码指纹：`fc5c09dd80f2d98a5eeab65f12fd4b3bfb77c1ef3df86deefff4f3afe45594bd`

## 要点（先看这里）

- 本轮验证：**可准出**——仓内产物一致性核对 CRITICAL 0、三方案齐备、`static`（shell-syntax）在目标机 115 实跑 `rc=0` 且指纹对齐；宿主前门已实跑验收（200 / 404 分支、SSE 121.8s、XFF 覆盖、日志五件套）。
- 证据：`static` 1 项通过（`latest/checks/shell-syntax.json`）；`unit` / `systest` / `e2e` 按测试计划表态 `not_needed` **豁免**（不产生证据义务）；真实验收证据为宿主实跑人工验证，明细见本报告「宿主验收证据」。
- 需要你处理 / 异常：无阻断项。两条 SUGGESTION（tasks §6 编号与标题残留、proposal 的 NSSM 安装口径未回注）已在一致性报告记账，不阻断。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | `complete` | `openspec instructions apply` = `all_done`，26/26 任务完成，`remaining=0`；`openspec validate windows-nginx-frontdoor` = valid |
| 三方案齐备 | `R=ok / P=ok / T=ok / 互引=ok` | `dev-notes/{requirements,proposals,test-plans}/windows-nginx-frontdoor/README.md` 均落盘且互引可检；`worktree_merge_check.py` 输出 `docs_triad: {"requirements":"ok","proposals":"ok","test-plans":"ok","cross_refs":"ok"}` |
| 本地镜像同步 | 不适用(本轮未改 skills/) | 仓内改动仅 change 产物、迭代三方案与运行手册；`skills/`、`skills/_shared/`、`.opencode/skills/` 零改动，无需同步本地镜像 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | `d43b212`（8 文件、532 行新增：change 四件套 + 三方案 + 运行手册）；随后 `2f43825` 提交一致性核对报告 |
| 2. 同步主干 | 执行 | `merge master --no-edit` 两次均 ort 自动合并（`180dff2`、`dc69f75`）；终态 `git rev-list --left-right --count master...HEAD` = `0 3`（0 behind） |
| 3. 冲突解决 | 不适用 | 两次合并无冲突，无需人工消解 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；明细落 `dev-notes/test-reports/windows-nginx-frontdoor/consistency-report.md`（WARNING 0，SUGGESTION 2） |
| 5. 推送 | 执行 | `push -u origin feature/windows-nginx-frontdoor` 成功，远端分支已建并设 upstream |
| 6. 检出 | 执行 | 目标机 115：base clone `~/.andops/repos/andops.git` → `worktree add ~/.andops/worktrees/andops/feature/windows-nginx-frontdoor`（HEAD `2f43825`，clean，0 behind master） |
| 7. 单元测试 | 不适用 | 测试计划 `unit: not_needed`（本轮未触及任何被测代码单元：`skills/`、`cli/`、`deploy/` 零改动） |
| 8. 构建/部署 | 执行 | 入口 `build` 幂等成功、零镜像产出（零工作负载项目）；本 change 的真实部署面是 Windows 宿主前门，已在实施阶段完成并在线（服务 `nginx` Running/Automatic） |
| 9. 系统内 / 端到端 | 不适用 | 测试计划 `systest: not_needed`（`deploy/` 零工作负载，无仓内运行时产物）；`e2e: not_needed`（本仓无项目运行时部署产物，硬套只会得到无关的仓内演练） |
| 10. 证据 | 执行 | `static` 证据 `latest/checks/shell-syntax.json`（rc=0，指纹 `fc5c09dd…` 与本树一致）；三层按表态豁免；一致性报告与验证报告落 `dev-notes/test-reports/windows-nginx-frontdoor/` |
| 11. 提交并推送 | 执行 | 证据 + 报告提交进当前分支并再次推送（见收尾提交） |

## 宿主验收证据（人工实跑，非仓内 junit）

| 需求 | 证据（2026-11-07 只读探测 + 实施期留痕） |
|------|------------------------------------------|
| R-1 | `netsh interface portproxy show v4tov4` 输出为空；`netstat -ano -p tcp` 见 `0.0.0.0:80` 由 nginx pid 29356 持有 |
| R-2 | `.31.4` 域名 `GET /api/status` = 200；显式 `Host: mynewapi-master.192.168.56.101.nip.io` = 200；`Host: foo.invalid` = 404；响应无指向 `.56.x` 的 `Location` |
| R-3 | `Get-Service nginx` = `Running` / `Automatic`；`Restart-Service nginx` 后仍 `Running`；`AppExit Default = Restart` |
| R-4 | `access.log` / `error.log` / `nginx.pid` / `service-stdout.log` / `service-stderr.log` 五件均存在；access 行含 `host=` `upstream=` `rt=` `urt=` `xff=` `incoming_xff=` |
| R-5 | SSE `stream:true` 单请求 121.8s、3865 块、首块 0.95s、最大块间隔 0.95s、收 `[DONE]`；前门 `access.log` 记 `rt=121.745`；全量日志 504 计数 0 |
| R-6 | 携带 `X-Forwarded-For: 1.2.3.4` 的请求在 access 记 `xff=<客户端地址> incoming_xff=1.2.3.4`；上游只收到客户端地址（`nginx.conf:57` 为覆盖式 `$remote_addr`） |
| R-7 | 切换顺序按 D7 执行（临时端口预校验 → 删 portproxy → 真实 `nginx -t` → 启动）；回滚命令固化于手册 §6，按用户指示未演练 |
| R-8 | `docs/user-guide/windows-nginx-frontdoor.md` 8 节齐备，命令块可原样执行 |
| 5.2 第二设备 | 用户于 2026-11-07 在同 WLAN 另一台设备实测确认通过，`tasks.md` 5.2 已置 `[x]` |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 6 | 目标机 base clone 缺新分支引用，首次 `fetch` 只取到 `HEAD` | 显式 fetch `refs/heads/feature/windows-nginx-frontdoor` 后 worktree 检出成功；非环境失败，不记账为阻断 |
| 步骤 2 | 首次合并后 master 又前进 1 个提交（worktree 在途盘点报告） | 再执行一次 `merge master`，无冲突；终态 0 behind（verify-standards §三 步骤 2） |
| 步骤 7 / 9 | 三层未产生分层 junit 证据 | 测试计划 `layer_stances` 三层 `not_needed` + 非空 reason，属**事前豁免**通道（AGENTS-test §1.3），不产生证据义务；非「激活未执行」的 `not_executed` |
| 步骤 8 | 仓内 `build` 零镜像，宿主前门部署不经入口 | 项目为零工作负载（`deploy/project.yaml` 空镜像清单）；真实部署面是宿主 nginx，按 design「产物不入库」由运行手册承载重建 |
| 验证面 | 真实验收为人工实跑，无 junit | e2e 对象在本仓不存在（零工作负载）；硬套仓内演练与验收面无关（test-plans `e2e` 理由） |
| 一致性核对 | SUGGESTION-1 / -2 | 无位置证据的定性建议，按 §七「记账 + 继续」处理，不阻断 |

## 三方案语义对齐结论（AI 判定）

| change | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|--------|----------------------------------------------|------|------|
| windows-nginx-frontdoor | 全覆盖：R-1..R-8 → D1..D8 一一对应；needed 层 = `static`（三层 `not_needed` 已表态豁免），通过标准 = `rc=0` + 指纹对齐，已达成；R-5/R-6 等高风险项另有宿主实跑证据 | 对齐 | 每条 R 项均有可追溯的技术决策与验证面；`static` 强制项独立于表态取证；宿主验收覆盖了仓内无法产生的入口行为证据；无「需求无决策」或「决策无需求」的空挂 |

## 图例

- 短把手：`windows-nginx-frontdoor` = 当前分支承载的 change 名（与 `dev-notes/test-reports/windows-nginx-frontdoor/` 同名）。

**最后更新**：2026-11-07
**版本**：1.0
