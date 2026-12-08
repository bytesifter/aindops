# 迭代技术方案：2026.12.05-converge-inventory-engine

- 分支：feature/converge-inventory-engine
- 批次：2026.12.05

## 背景与约束

- 本迭代为 **feature worktree**，承载 10 个 `skip_specs: true` 的 change（`openspec/` 不设 specs，判据 `AGENTS.md` §六.9）；台账锁定与写动作只在 master 侧，本树不执行 `append`。
- 共享文件冲突链决定实施顺序：`worktree_inventory.py`（D-47 → F-187 → F-95）、`ledger.py`（F-185 `query` → D-46 `stats`）、`volume_report.py`（F-185 信封 → F-137 口径）、`raw-evidence-contract`（F-137 §五 → F-142 追加 runs 通道边界）、`dsh_sessions.py`（F-95）。
- 跨 change 依赖：D-44 先交付 `skills/_shared/dsh_session_log.py`，D-46 只消费；D-47 先收敛目标机根，F-187 在其后修点位（D-47 design D5）。
- 目标机为只读取数面；D-47 的存量迁移与 F-180 的样本窗口都需机主授权，D-47 还要求全量备份与迁移对账。
- `runs` 体积软线 12 MiB 不变；[禁止] 历史重写（`norms/flow/AGENTS-deploy.md:278`）；F-137 与 F-142 同批串行——F-137 先处理存量、F-142 后处理未来轮次，同一批 run 目不得各处理一次（2026-12-06 裁决）。
- 契约权威源：`norms/core/raw-evidence-contract.md` 是正文，`skills/_shared/references/` 是生成快照；快照与 `.dsh` 副本只能由生成器同步，[禁止] 手改。
- 项目测试义务 = 2 unit + 1 systest + 1 e2e（`deploy/project.yaml`：`aindops` unit / systest，`cli` unit，e2e 项目一份）。
- F-180 的真机两轮验收依赖**专用样本机**这一运行时输入；无样本机时按 `not_executed` 如实记录，不得以离线证据替代。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 实施顺序：D-47 → F-187 → F-95 → F-185 → F-137 → D-44 → D-46 → D-10 → F-180 | 根先定、点位后修；同文件链按「信封先、口径后」「query 先、stats 后」串行；读取器先交付再消费 | F-187 先于 D-47：其双根探底会被根收敛重构一次，否决 |
| D2 | 目标机 home 收敛到 `~/.aindops` 物理根，旧根 `~/.andops` 以 symlink 兼容一个部署周期；入口新名 `AINDOPS_HOME`，旧名 `ANDOPS_HOME` 读时告警 | 新根已是当前 repos / worktrees 的落点；symlink 给旧分支入口与机器域脚本留窗口 | 旧根原地收敛：反向改写已合并的改名裁决，且旧根基线陈旧，否决 |
| D3 | repo 定位 = 候选根 × 候选仓名实存探测 + `git rev-parse --is-bare-repository` 校验；不读声明面 | 两处声明均无 repo 字段，凭 namespace 拼路径是现行 bug；实存探测同时覆盖旧仓名 | 仅探新根：旧根存量仓漏检；要求人填 repo 名：目标机现状不允许每轮手工声明，否决 |
| D4 | 三面板逐段哨兵 rc（`<MARK>-rc=$?`），整段 ssh rc 只判可达性；`source` 三态并增 `faces` | 末段的失败兜底 echo 恒 rc=0，吞掉 git 失败，是「observed + 空集」假象的根因 | 只判末段 rc：现行 bug；stderr 文本匹配：脆，否决 |
| D5 | 会话归属 = 宿主投影事实优先 + `norm_key` 归一化 + 最长前缀；新增 `ghost_sessions` 面与 `source` 三态 | 字面目录相等会漏「子目录启动 / 盘符大小写 / 嵌套 worktree」并产幽灵；未观测必须与空集可分 | 继续字面匹配：回收前置可被再次失真满足；把幽灵并入 E3：对象语义混淆，否决 |
| D6 | 三引擎默认输出统一信封摘要，`--json` 保持现行全量逐字节兼容；`worktree_inventory` / `ledger query` 新增 `--full`，三引擎补 `--out` | `--json` 全量是 audit / gate / classify 的既有消费面，直接翻转语义会破坏兼容锁 | 直接改 `--json` 为摘要：下游全量消费者断裂，否决 |
| D7 | 体积计量改 HEAD 跟踪树（`git ls-tree`）并输出 `basis`；预算读 `norms/agents-defaults.yaml`；30 天净增覆盖两类 `runs` 根并增 `growth_30d_bytes` | 工作树口径把忽略残留算进体积；预算路径失效使 `load_budget()` 静默回退；现有 pathspec 命中 0 行 | 保持工作树口径：忽略残留会复发；只修预算路径：留下净增假象，否决 |
| D8 | `runs` 瘦身 = 每根保留最近 3 轮 + 确定性 `archive.zip` + `git rm`；预算线维持 12 MiB | 仓内压缩落在红线允许的「归档」内，无损且可由测量器机械验收；K=3 实测合计 9,989,632 B（79.4%） | 纯删除：旧证据只剩 git 历史，HEAD 不可直读；上调预算：只消音不减字节，否决 |
| D9 | raw / `runs` 边界写进核心契约源 `norms/core/raw-evidence-contract.md` §五，快照与镜像由生成器再生；`runs` 外置须另立 change | 边界若只留 design，后续容易把 runs 误送 raw 外置通道；核心源是唯一权威，手改快照必红 | 只写 design / 手改快照：前者不可复核，后者违反单一权威，否决 |
| D10 | 会话日志读取器唯一：`skills/_shared/dsh_session_log.py` 由 D-44 交付，D-46 只消费；`import zstandard` 只允许命中 `dsh_source.py` / `dsh_session_log.py` | 两 change 各自解码会让身份键与去重口径分叉；D-44 已定义读取面、身份键与父链 | 各自实现全帧扫描：第二套解码，口径分叉，否决 |
| D11 | 运营指标四段 + 台账 `stats --daily`；迁移批次不入日序列，快照键标 `snapshot_only` | 迁移事件 `ts` 是写入时点而非业务日，混入会产负存量与不可解释 lead time；当前在途不可回溯 | 只存 README 数字：无法机械复核；按 payload 业务日全局重排：负存量，否决 |
| D12 | 审计看板收敛为单一产品：结论页三块，E1-E4 / ns / 镜像移附录对账清单；「价值」= 判定动作；D-46 / D-44 指标后置 | 5 秒面回答「在途 / 值不值得 / 下一步」，对账回答「环境脏不脏」，两者混页会稀释主题 | 删除残留输出：增加 tidy / discard 跨 skill 契约改动；预留空指标列：会误导为「不可得」，否决 |
| D13 | 专用样本机 + 有界窗口：`SAMPLE_MACHINE` / `SAMPLE_WINDOW_TTL_SECONDS` 声明，`machine.sh sample open/close/status` 走 G7 两段式与定时回退；不新增基线单元 | 停 kubelet 属环境级破坏，共享机不可用；过程型意图挂在 `ensure-k8s` / `ensure-kubelet-autostart` 下游即可 | 混沌注入授权面：扩大破坏面；停共享机 kubelet：影响同机租户，否决 |
| D14 | 目标机迁移 = 备份 → 预清理 → 并仓 → 迁树 `repair` → 旧根 symlink → `check` 验收；基准树按 `origin/master` 重建，不搬脏态 | worktree 的 `.git` 指针含绝对路径，裸 `mv` 后必须 repair；基准树 6506 条 staged 删除是陈旧脏态 | 裸 `mv` 后不管：树不可用；原样搬脏态：把陈旧基线带入新根，否决 |
| D15 | `runs` 未来轮次按龄外置：F-137 管存量仓内归档、F-142 管未来轮次外置；每根保留 `latest/` + 3 轮，更早 zip 到 `~/.aindops/evidence/` 并写同根 `runs/manifest.jsonl`，门 11 后、证据提交前执行 | F-137 一次性降不到增长机制；门禁只扫 `latest/`、门 11 只看当前轮，历史轮次外置不影响判据；独立工具 / manifest 与 raw 通道分开 | 收证时就外置：要改收证路径与门 11 两侧，超出本批；复用 raw 通道：manifest 语义混账，否决 |

## 关键取舍

- **先定根、后修点位（D1/D2）**：付出「D-47 机主授权可能阻塞 F-187 这个 P0」的等待成本；换来点位修复不在双根假设上返工、目标机三面一次收敛。
- **摘要层不翻转 `--json`（D6）**：付出「摘要收益只覆盖新调用，旧消费面仍读全量」的代价；换来 audit / gate / classify 全量契约不破。
- **仓内归档而非纯删除（D8）**：多付约 2.0 MB git 对象、克隆体积不降反增，换 HEAD 可直接解压复核与审计可读性；预算余量约 2.5 MB，按近 30 天增速仍可能复超，届时交 F-142 或台账复议。
- **会话归属 fail-closed（D5）**：`partial` / `unobserved` 时保留工作树并记 `blocked-host`，付出「回收被暂缓」的代价；换来删除前置不再被失真判定满足。
- **契约扩触碰集（D9）**：`norms/core/raw-evidence-contract.md` 不在初始触碰集，扩范围需人裁决；不批准则 §五 不落文字，边界只留 design。
- **F-137 与 F-142 的先后（D8/D15）**：同批串行——F-137 先保留存量仓内归档（第 3 组数据动作保留），F-142 后落未来轮次外置；同一批 run 目不得各处理一次。
- **专用样本机的机器占用（D13）**：付出「需一台专用机 + 一次性窗口」的成本；换真机 stale 放行判据可验，不再以离线证据代偿。2026-12-06 机主指定 115 在迁移后执行（见 D13 的 change 裁决），G7 与租户证据不豁免。
- **HEAD 稳定 vs 克隆仍增（D15）**：F-142 只把 `runs` 的 HEAD 树稳定在保留窗口内，当前轮仍会入一次 git 历史；付出「克隆每轮仍有一次增量」的代价，换不重写历史与门禁零改动。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 所有经 `aind update` 安装本体系的项目 | 盘点 JSON 增 `ghost_sessions` / `source` 三态 / `faces`，对象闭集升 15 类；`volume_report` 增信封与 `basis` / `growth_30d_bytes`；`machine-standards.md` 增样本窗口规则；`AGENTS-deploy.md` §五 / §3.2 / §九 更新；`runs` 留档件外置通道（每根 `runs/manifest.jsonl` + `runs_evidence.py`） | 是（严格按旧 schema 解析的消费方需同步；runs 外置须在收口链路执行） | 本迭代各 change，随版本分发 |
| 目标机存量数据与入口调用方（`~/.andops` 旧根） | 一次性迁移到 `~/.aindops`；旧根仅保留一个部署周期 symlink；显式 `ANDOPS_HOME` 旧名读时告警 | 是（直写旧路径的机器域脚本需在兼容期内改新名） | `unify-andops-home-root` |
