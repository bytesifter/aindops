# 单元测试报告 add-machine-analysis-and-reclaim-hygiene

- 时间：2026-10-11 15:53:22
- 应用：andops
- 分支：feature/add-machine-analysis-and-reclaim-hygiene
- 档位（profile）：delivery
- 标准版本：references/verify-standards.md 1.5

## 摘要

- 用例数：43
- 通过：43
- 失败：0
- 覆盖率：未统计（本次为规范 / skill 文本与脚本变更）
- 结论：pass

## 变更完整性前置门禁（§二留痕）

- `worktree_merge_check.py --completeness-only`：`add-machine-analysis-and-reclaim-hygiene` 16/16 complete；`add-iteration-efficiency-analysis-report` 9/9 complete。
- 判定：本分支携带的 changes **全部 complete** → 放行。理由：无未完成 apply 任务；`add-iteration-efficiency-analysis-report` 收敛于已有 master 上的收尾（复现脚本 + 勾选），非 apply 未完成。

## 明细（smoke 档可省略）

| 用例 | 结果 | 备注 |
|------|------|------|
| pytest `skills/_shared/tests`（43 项） | pass | `python -m pytest skills/_shared/tests -q` → 43 passed |
| 规范一致性检查器 `check_norms.py` | pass | errors 0 / warnings 0 |
| 副本同步检查 `check_skill_copy_sync.py` | pass | `skills/` vs `.opencode/skills/` 0 处不一致 |
| 机器 skill `bash -n`（8 个脚本） | pass | machine.sh / lib/common.sh / analyze/analyze.sh / reclaim/{hygiene,buildcache}.sh / configure-{monitor,k8s,buildkit}.sh |
| `analyze` 只读断言（grep） | pass | 无写命令（仅注释命中 rm / kubectl apply / prune） |
| 分析层 `machine.sh analyze --machine 101 --json` | pass | 合法 JSON；机器域候选含 `/root/andops-monitor`、`/root/k8s-prep`、`/root/monitor-prep`、`/var/lib/buildkit`；应用对象（`/root/myagent` 等）仅进只读清单 |
| 标准台账 grep | pass | 六档 / 域判定函数 / 原语映射 / 一次性中间物 命中（6） |
| 101 只读就绪 `check.sh`（改动前后） | pass | 全项 PASS（OS/运行时/集群/监控） |
| 101 `reclaim --tier hygiene`（幂等） | pass | 白名单 `/root/andops-*`、`/root/*-prep` 清空（`/root` 1.4G→25M）；白名单外 `.kube/.ssh/.docker` 完好；重跑「未发现中间物」 |
| 101 `reclaim --tier buildcache` | pass | `buildctl prune --keep-storage 10240 --keep-duration 336h` rc 0；Total 保持 `max(10GB, 近14天)=13.21GB`（无旧缓存可释放，策略按设计只保不误删） |
| 101 `configure-buildkit`（写 gcpolicy） | pass | `/etc/buildkit/buildkitd.toml` 含 `maxUsedSpace="10GB"` / `keepDuration="336h"`；buildkitd active |
| 101 `configure-monitor` / `configure-k8s`（供给卫生） | pass | 重跑后 `/root/andops-monitor`、`/root/andops-k8s` 不残留；监控三件套 active；集群重建后 Node Ready |

## 关键风险

- 本次变更以 skill 行为标准文本 + 机器脚本为主，无共享 Python 逻辑改动；共享模块单测 43 项全绿。
- `.opencode/` 副本随源同步后经 `check_skill_copy_sync.py` 校验一致（0 处不一致）。
- **Windows 工作区 CRLF 检出**：远程 Ubuntu bash 直接消费 `am_pipe_payload` 的 CRLF 会报 `$'\r'`；本次在 Windows 侧以 `tr -d '\r'` 适配后才跑通（既有环境问题，非本变更引入；建议另立事项加 `.gitattributes`/约定 LF 运行）。
