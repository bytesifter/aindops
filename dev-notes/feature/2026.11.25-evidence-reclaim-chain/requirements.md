# 迭代需求：2026.11.25-evidence-reclaim-chain

- 分支：feature/evidence-reclaim-chain
- 批次：2026.11.25

## 需求清单

- R-1 执行入口（部署基准 `master`）不得出现在治理报告的任何候选 / 残留小节，其处置固定为 `keep`（F-86）
- R-2 回收判据① 的「被 `.gitignore` 覆盖」在两档探针（目录级 `-- <目录>/`、文件级 `-- <目录>/<文件>`）下可机械复核；仓库 `.gitignore` 补齐缓存白名单目录（F-80）
- R-3 树根 / 源码树下的未跟踪散落件被机械判为「违规落点」并可列出；准出提交按白名单路径执行（F-75）
- R-4 删除终态中「空壳目录节点删不掉」可记为 `失败(blocked-shell)` 并带锁诊断（退避重试 + 诊断输出）（F-84）
- R-5 治理 / 废弃报告的结果节非空可被校验器机械判定，且在收尾处以命令强制执行（F-74）
- R-6 显式 `EV_ROOT` 非法（相对路径 / 全角冒号 / 反斜杠 / 越界）时入口拒跑、回显原值且不建目录；`EV_LATEST` 限 `.` 或单段（F-71）
- R-7 目标机一次性域按年龄门枚举、`--dry-run` 列出路径 / 字节 / mtime、`--yes` 才回收并出四态（F-100）
- R-8 卡死 Job pod 占用的 ns 在「全部 Running 均超 deadline + 显式 `--reclaim-stale`」下可回收；健康 Running 仍拒收（F-61）

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P2 | 报告候选口径失真；误删风险由 discard 逐对象复验兜底 |
| R-2 | P2 | 例外判据不一致，直接影响 discard 通道 2 判定 |
| R-3 | P2 | 散落件无守卫，靠人扫 `git status`；提交夹带风险 |
| R-4 | P2 | 末态不可记，删除闭环记账失真 |
| R-5 | P1 | 动作已做、记录为空，下一轮以过时清单为基线 |
| R-6 | P1 | 落盘路径损坏，证据不可复算且每轮可复发 |
| R-7 | P2 | 目标机存量 23 项无回收通道，验收判据无法前进 |
| R-8 | P2 | 卡死域回收不可用；镜像误删风险要求显式判据 |

## 判据摘要

- R-1：报告残区小节 grep `/worktrees/andops/master` 零命中；`norms/flow/governance-standards.md` 含 `is_master` 排除句
- R-2：三个白名单目录 `git check-ignore -q -- <目录>/` rc=0；文件级探针亦成立
- R-3：`skills/_shared/tests/check_stray_files.py` 对树根散落件 rc=1、暂存后 rc=0
- R-4：`skills/_shared/worktree_shell_clean.py` 对锁定空目录输出 `blocked-shell` + `diagnostics`，释放后 `reclaimed`
- R-5：`check_report_schema.py --report` 对空结果节 rc=1、有实义行 rc=0
- R-6：三类非法 `EV_ROOT` 入口 rc≠0 且无目录产生；含空格合法路径通过
- R-7：假 `ANDOPS_HOME` 下 dry-run 列 2 项、`--yes` 后旧项消失、新项保留；101 上清单递减
- R-8：假 kubectl 下健康 Running 拒收、全 stale 无开关拒收、全 stale + 开关放行；101 上卡死 Job 实测

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| governance-standards / 报告模板 / discard-standards | 候选排除口径 | 否 | exclude-deploy-baseline-from-residue |
| `.gitignore` / safety-redlines 判据① | 探针两档 + 忽略面补齐 | 否 | clarify-ignored-exemption-coverage |
| check_stray_files（新增）/ verify-standards | 散落件守卫 + 白名单提交 | 否 | audit-workspace-strays |
| reclaim-contract / safety-redlines / worktree_shell_clean（新增） | `blocked-shell` 子因 + 重试诊断 | 否 | retry-empty-worktree-dir |
| report-contract / check_report_schema / 两处调用点 | 结果节非空 | 否 | anchor-discard-result |
| evidence-contract / deploy.sh / 契约测试 | `EV_ROOT` 三判据 | 否 | trace-garbled-evidence-path |
| AGENTS-deploy §3.2 / agents-defaults / prune | tmp 面年龄门 | 否 | extend-once-domain-reclaim |
| AGENTS-deploy §3.2 / agents-defaults / recycle | stale 越权判据（缺省行为不变） | 否 | recycle-pod-health-aware |
