# 迭代需求：2026.12.05-converge-inventory-engine

- 分支：feature/converge-inventory-engine
- 批次：2026.12.05

## 需求清单

- R-1 目标机 AINDops 根收敛：双根（`~/.andops` 旧根与 `~/.aindops` 新根）收敛为单一物理根，入口默认改 `AINDOPS_HOME`、旧名 `ANDOPS_HOME` 兼容一个部署周期，旧根以符号链接过渡。
- R-2 目标机点位探测：repo 定位由「旧根 + namespace 派生」改为「根 × 仓名实存探测 + bare 仓校验」，三面板逐段哨兵 rc，`source` 记 `observed` / `partial:<faces>` / `unobserved:<reason>`，空集与未观测可判。
- R-3 会话归属与幽灵盘点：引擎会话归属改「宿主投影事实优先 + 归一化对拍」，`category` 扩为 `master` / `attached` / `orphan` / `ghost`，新增 `ghost_sessions` 面与 `source` 三态，治理报告增稳定小节，admit 回收前置在未观测时 fail-closed。
- R-4 引擎输出摘要接口：三引擎（`worktree_inventory.py` / `ledger.py query` / `volume_report.py`）默认输出统一信封摘要，`--json` 保持现行全量逐字节兼容；`worktree_inventory.py` / `ledger.py query` 新增 `--full`，三引擎补 `--out` 落盘。
- R-5 体积测量口径：预算读取改 `norms/agents-defaults.yaml`；四分项「字节 / 件数」改按 `git` 跟踪面（HEAD 树）计量；30 天净增覆盖全部 `runs` 根并新增 `growth_30d_bytes`。
- R-6 `runs` 存量瘦身：每个证据根保留最近 3 个 run 目，更早轮次确定性压入同根 `runs/archive.zip` 后 `git rm`，验收 `runs` 分项 `over=false`，[禁止] 历史重写。
- R-7 raw 与 `runs` 契约边界：`norms/core/raw-evidence-contract.md` 增「与 `test-reports/runs` 的边界」§五并升版，快照与 `.dsh` 镜像由生成器同步，`runs` 外置不得借 raw 通道。
- R-8 上下文成本账：新增 `dsh_session_log.py` 只读读取器与 `context_cost_ledger.py`，按事件身份去重派生每轮 / 每动作 / 每会话三列 token 与注入字节，落 V0 基线并支持 `--verify` 三态复算。
- R-9 运营指标观测：台账 `stats` 增可选日序列（迁移批次单列、lead time 覆盖记因），新增 `loop_ops_metrics.py` 输出 skill 命中 / 迭代载体 / change / 台账吞吐四段与 V0 基线，冻结键与快照键分列。
- R-10 审计看板收敛：`aind-worktree-audit` 收敛为单一在途价值看板，结论页只答「什么还在途 / 值不值得 / 下一步」，E1-E4 / ns / 镜像残留移入证据附录对账清单，「价值」措辞裁决为判定动作。
- R-11 专用样本机能力：机器声明面增 `SAMPLE_MACHINE` / `SAMPLE_WINDOW_TTL_SECONDS`，`machine.sh sample` 提供 `open` / `close` / `status`，走 G7 两段式与有界自动回退，[禁止] 共享机 / `active` 缺省 / 新增基线单元。
- R-12 `runs` 未来轮次按龄外置：F-137 合流后，每个证据根保留 `latest/` + 最近 3 个 run 目，更早轮次按确定性 zip 外置到 `~/.aindops/evidence/` 并写同根 `runs/manifest.jsonl`，`runs_evidence.py` 提供 `externalize` / `verify`，门 11 后、证据提交前执行，[禁止] 触碰 F-137 已归档的 392 目 / 98 个 zip。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 台账 D-47 评分 61；根不先定，R-2 点位修复会在双根假设上返工 |
| R-2 | P0 | 台账 F-187 评分 70；目标机三面全空假绿，直接失效盘点与回收候选 |
| R-3 | P1 | 台账 F-95 评分 63；回收前置被失真判定满足，幽灵跨轮累积 |
| R-4 | P1 | 台账 F-185 评分 51；引擎全量输出占模型工具输出 15%，接口缺陷持续付费 |
| R-5 | P1 | 台账 F-137 评分 56；测量假象（预算未读 / 净增 0 行）使治理数据不可复核 |
| R-6 | P1 | 同 F-137；存量已超软线 63.8%，无回收路径则每轮只增不减 |
| R-7 | P1 | 同 F-137；边界不写死会把 `runs` 误送 raw 外置通道；F-142 的独立外置通道须与 raw 通道分开 |
| R-8 | P1 | 台账 D-44 评分 51；无成本账则每次优化重付人工，旧快照不可复算 |
| R-9 | P1 | 台账 D-46 评分 52；运营环观测面缺失，skill 价值与加载预算裁决无机械锚 |
| R-10 | P2 | 台账 D-10 评分 49；5 秒结论页混入对账，主题稀释但不阻断闭环 |
| R-11 | P2 | 台账 F-180 评分 40；真机 stale 样本长期只有离线代偿证据 |
| R-12 | P1 | 台账 F-142 评分 51；F-137 只解当前存量，不外置未来轮次则 HEAD tree 继续线性增长 |

## 判据摘要

- R-1：`deploy.sh` 默认解析输出 `<home>/tmp/aindops` 且 `AINDOPS_HOME` 覆盖生效；`grep -c '~/.andops' skills/_shared/worktree_inventory.py` 为 0；迁移后 `check --json` 输出 `overall=pass`，旧根为 symlink 且备份 `sha256` 对账通过。
- R-2：单测覆盖「repo 不存在但 ssh rc=0」「git 段失败但末段 echo 成功」「命中新根 / 旧根」三态；`source` 为三态字符串，失败面 `branches` / `worktrees` 为 `None`；合并后 `aind-env-tidy` 重测三面并对照 2026-11-28 的 100 条基线。
- R-3：DSH 双 schema 投影、子目录 / 大小写 / 嵌套 worktree、四值 `category`、`ghost_sessions_source` 未观测不记空集、报告小节结构与 admit `blocked-host` 用例全绿。
- R-4：`worktree_inventory.py --json` 全量输出由既有逐字节锁测试保持；`ledger.py query --full` 仍返回 `{"rows", "count"}`；`volume_report.py --out` 与 stdout 的 `sections` 深比较相等；三对 `.dsh` 镜像哈希相等。
- R-5：`load_budget()` 返回四键且 `runs_max_bytes=12582912`；输出 `basis="git-head"`；`growth_30d_bytes` 非 0（2026-12-05 基线期约 17.36 MB，30 天窗口滚动后以当次求值为准）；新增 `test_volume_report.py` 全绿。
- R-6：dry-run 输出 `roots=206 / kept_runs=510 / to_archive_dirs=392 / zip_roots=98 / projected_bytes≈9,989,632`；98 个 zip `testzip()` 失败 0；瘦身后 `volume_report` 的 `runs.over=false` 且 `any_over=false`。
- R-7：`norms/core/raw-evidence-contract.md` 含 §五且版本 1.1；`check_core_snapshot.py` / `check_skill_copy_sync.py` rc=0；`check_norms.py .` rc=0。
- R-8：`pytest` 新增读取器与成本账用例全绿；`--strict` 跑 V0 快照后 `--verify` 返回 `verified`；`grep -rn "import zstandard" skills/_shared` 仅命中 `dsh_source.py` / `dsh_session_log.py`。
- R-9：固定窗口 `loop_ops_metrics.py --json` 的 `skill_hits` / `changes` / `ledger.daily` / `ledger.lead_time` 重跑 JSON 等值；`stats --daily` 默认键不变且 `migration_batch` 不入日序列；缺 zstd / 无会话根记因不吞 0。
- R-10：`worktree-audit-report.md` 结论页三块、无 `### 残留清单`、附录含 `### 对账清单（E1-E4 / ns / 镜像）`；`audit-standards.md` 禁用词只出现在 `[禁止]` 行；`check_skill_contracts.py` / `check_skill_copy_sync.py` rc=0。
- R-11：`sample-window.test.sh` 全绿（声明 off / 缺键 / 非显式机器 / `OWNER_GATE=off` / TTL 越界 / 租户证据 / 定时器不可用均 rc=4 零写）；`SAMPLE_MACHINE=on` 仅命中样本机声明；`capabilities.tsv` 零改动；真机两轮验收有证据或如实 `not_executed`。
- R-12：`runs_evidence.py externalize --dry-run` 对当前仓输出 `to_externalize=0` 且 `archive.zip` 不在清单；4 个 run 目的临时用例只移最旧 1 目、manifest 字段齐备、`verify` rc=0；重复外置报 duplicate；门 11 后、证据提交前的 `git status` 显示当前轮未动。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 所有经 `aind update` 安装本体系的项目 | 盘点 JSON 增 `ghost_sessions` / `source` 三态 / `faces`，对象闭集升 15 类；`volume_report` 增信封与 `basis` / `growth_30d_bytes`；`machine-standards.md` 增样本窗口规则；`AGENTS-deploy.md` §五 / §3.2 / §九 更新；`runs` 留档件外置通道（每根 `runs/manifest.jsonl` + `runs_evidence.py`） | 是（严格按旧 schema 解析的消费方需同步；runs 外置须在收口链路执行） | 本迭代各 change，随版本分发 |
| 目标机存量数据与入口调用方（`~/.andops` 旧根） | 一次性迁移到 `~/.aindops`；旧根仅保留一个部署周期 symlink；显式 `ANDOPS_HOME` 旧名读时告警 | 是（直写旧路径的机器域脚本需在兼容期内改新名） | `unify-andops-home-root` |
