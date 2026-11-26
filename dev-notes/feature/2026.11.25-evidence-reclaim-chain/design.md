# 迭代技术方案：2026.11.25-evidence-reclaim-chain

- 分支：feature/evidence-reclaim-chain
- 批次：2026.11.25

## 背景与约束

- 规范已四层化（`norms/core` / `norms/flow` / `norms/team`）；core 契约在 skill 侧为生成快照（`skills/_shared/references/`），[禁止] 手改，须跑 `skills/_shared/sync_core_snapshot.py`。
- 部署域入口只有 `deploy/deploy.sh` 一个；测试与回收一律经入口动词执行，[禁止] skill 内自跑。
- 报告结构是稳定接口（`discard` 按 6 个稳定小节取候选），模板与 schema 任何改动都要对拍 `check_report_schema.py`。
- 目标机取 `machines/active`（101）；分层测试与不可逆回收都必须在目标机执行。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | F-86 判据落 `norms/flow/governance-standards.md`（执行入口不成行），报告模板加脚注 | flow 是该 skill 标准唯一权威；模板脚注跨轮生效 | 改 skill references：已退化为指针，会撞「禁止复述正文」 |
| D2 | F-80 补仓库 `.gitignore` + 判据① 探针两档（目录级须带尾斜杠） | 目录级探针实测仅在目录已存在或不带斜杠时成立；补条目后跨机一致 | 只改探针口径：新缓存目录每次都要解释，且 `git status` 与 `check-ignore` 继续分裂 |
| D3 | F-75 不增生命周期对象类型：以 `AGENTS-project.md` §5.2 的 `temp/` 为声明落点，补只读守卫 + 白名单提交 | 规范已存在、缺执行面；增型会与 §5.2 同主题两处正文 | 新增 `scratch` 类型：要改 A/B/C 表 + 报告候选小节 + 快照，且与 §5.2 重叠 |
| D4 | F-84 四态闭集不动，`blocked-shell` 作为「失败」子因；辅助脚本只删空目录 | 保持 `reclaim-contract` 四态名与所有引用；避免递归删除后门 | 新增第五态：破坏四态契约与下游检查 |
| D5 | F-74 扩展既有 `check_report_schema.py`（必填节非空），调用点落两处 flow 标准 | 唯一结构校验器；调用点按产出 skill 归位 | 新建独立脚本：两套报告校验 |
| D6 | F-71 三判据（绝对 / 无损坏字符 / 落点范围）+ `test` 动词创建后回查；范围允许执行机临时根 | 契约测试沙箱在 `/tmp`，过窄会误杀；损坏路径由绝对 + 字符判据兜住 | 只做绝对路径判据：含空格合法目录会被误拒 |
| D7 | F-100 `prune --scope images\|tmp\|all`（缺省 images 零回归），年龄门进取值面 | 入口动词闭集不扩；dry-run 必须可读 | 新增 `prune-tmp` 动词：扩大入口契约面 |
| D8 | F-61 守卫改 JSON 分类：全部 Running 均属 Job 且超 `deadline + grace` 才在 `--reclaim-stale` 下放行 | deadline 是声明式事实；不带开关行为不变 | 自动健康判定 / 放宽为 `--force`：前者把删除交给启发式，后者违反安全地板 |

## 关键取舍

- 放弃「给临时件建模型」（省一轮模型改动，代价是 scratch 仍无对象类型，只能按落点判违规）。
- 放弃「自动 stale 判定」：所有越权必须人给开关，代价是多一次显式参数，换来删除可复核。
- 放弃「入口 prune 直连 registry 枚举」：维持调用方显式指认，避免把保留集当回收清单。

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
| AGENTS-deploy §3.2 / agents-defaults / recycle | stale 越权判据 | 否 | recycle-pod-health-aware |
