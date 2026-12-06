# Design

## Context

现状口径（以 2026-12-05 实测为准，D-47 登记证据为 2026-12-02，迁移执行前 [必须] 重盘）：

- 旧根 `~/.andops` 987M：`repos/andops.git`、`repos/myagent.git`、`repos/mynewapi.git` 三仓；`worktrees/andops/master` 基准树仍在且 dirty（6506 条 staged 删除，`dev-notes/governance/20261201-145127/report.md:150`、`dev-notes/governance/20261205-130910/report.md:81`）；`tmp/andops` 896K 一次性域产物连续两轮未清（`dev-notes/governance/20261205-121620/report.md:16`）；9 棵旧 feature 树已在 12-05 清理。
- 新根 `~/.aindops` 19M：`repos/andops.git`（`master@84723148`，落后现行 tip、可快进）；`worktrees/andops/feature/` 空目录。
- 入口 `deploy/deploy.sh:272`：`andops_tmp_root() { printf '%s' "${ANDOPS_HOME:-/root/.andops}/tmp/andops"; }`——默认旧根且一次性域段写死 `andops`；`:733` 机器域合成读的键名是 `andops_home`，而缺省权威 `norms/agents-defaults.yaml:275` 已写成 `aindops_home`，当前实际注入不到 `ANDOPS_HOME`。
- 引擎 `skills/_shared/worktree_inventory.py:651-652`（分支 / worktree 面）与 `:883`（stash 面）均以 `~/.andops` + namespace 派生目标机路径；`:638` docstring 还写「旧根，保留兼容」。
- 规范 `norms/flow/AGENTS-deploy.md:223-225` 已把目标机目录约定写成 `~/.aindops`；`:231` 的执行树快照路径写成 `tmp/aindops/<ns>/_tree/<fp8>/`，与入口实际的 `tmp/andops` 不一致。
- 先例：CLI 用户级主目录已按 `cli/src/installs.ts:66-89` 收敛为 `AINDOPS_HOME` 优先、旧名 `ANDOPS_HOME` 兼容读一版、`~/.andops` 回退读 + 告警。
- 约束：目标机写操作受 `norms/core/safety-redlines.md` §二 红线约束（[禁止] skill 操作目标机非 git 文件）；机器共享给 andops / myagent / mynewapi 三个项目，迁移不是单项目内部动作。D-47 的 D5=1 已裁定「存量迁移与入口默认切换需机主确认」。

## Goals / Non-Goals

**Goals：**

- 目标机只保留一个物理 home 根；入口、引擎、规范三者指向同一根。
- 旧根的仓 / 在用工作树 / 用户级文件可逆地并入新根，旧路径在一个部署周期内仍可用。
- 入口默认值切到新根，且旧变量名与旧路径在窗口内不影响被部署分支自带的旧版入口。

**Non-Goals：**

- 不修 F-187 的仓名派生（`aindops.git` vs `andops.git`）与 ssh 面板 rc 语义；不把「盘点三面 observed」作为本 change 的验收条件。
- 不迁移机器域脚本（`aind-machine-*` / floor guards / `common.sh`）里的 `ANDOPS_HOME` 变量名；窗口内由旧名读取与旧根别名覆盖。
- 不替 myagent / mynewapi 发布各自 `deploy.sh` 新版本；只迁移它们在目标机上的根数据，入口由旧根别名兼容。
- 不把迁移做成常驻命令或新 skill；迁移是一次性、机主授权的运维动作（见 D6）。

## Decisions

### D1 目标根选型：新根迁移（`~/.aindops`），旧根改一次性 symlink 别名（对照「旧根原地收敛」）

- **选择**：新根为唯一物理根；存量迁入后，`~/.andops` 改为指向 `~/.aindops` 的 symlink，保留一个部署周期，窗口结束移除。
- **理由**：产品标识面改名已合并（`rename-aindops-surface` 2026-12-01），CLI、docs、norms 与 agents-defaults 均已按 `~/.aindops` 收敛；新根 bare 比旧根 bare 更新（`84723148` vs `1c31ea87`），旧根是待清理的陈旧基线负债。symlink 让「入口 = 被部署分支自带的版本」下的旧入口（默认 `/root/.andops`）继续可跑，避免双物理根继续分叉。
- **备选与拒绝**：①旧根原地收敛（保留 `~/.andops` 物理根、删新根）——要反向改写已合并的改名裁决与 CLI / docs / norms，且旧根基线陈旧、9 树刚清，迁移收益为负；②维持双根只做文档说明——即现状，D-47 的三链分裂与 F-187 返工成本不变；③新根迁移但不保留旧根别名——旧分支入口与机器域脚本在窗口内写旧路径会失败。
- **边界**：兼容别名不是第二根；`readlink -f ~/.andops` 必须等于 `~/.aindops`，迁移后禁止在旧路径下产生新物理对象。

### D2 存量迁移面 = 3 仓 + 在用 worktrees + 用户级文件；tmp 不迁移

- **选择**：逐项目并仓。同名仓两侧都在时，先比较 `master` 祖先关系：一侧是另一侧祖先则取更新的一侧；分叉则停止交人，[禁止] `--force` / 改写 ref。取定后把迁出仓的 tags 与缺失 heads 以 `git fetch <迁出仓> 'refs/tags/*:refs/tags/*'` 等方式并入，迁出仓整仓归档不删。
- **工作树**：只迁移有分支承载且仍在用的树；已合并 / stale 树先经 `aind-feature-discard` 回收（12-05 已清 9 棵，执行前重盘）；迁移后在目标仓执行 `git worktree repair <新路径>`，并 `git worktree list` 复核路径全部落在新根。
- **用户级文件**：`installs.json` / `evidence/` / `backup/` 等按「目录合并、同名不覆盖、旧件带 `.pre-migration` 后缀归档」处理；先列清单再动手。
- **tmp**：一次性域不迁移。先把需留存证据归档到 `~/.aindops/evidence/<project>/`，再按年龄门与活跃 Job 认领检查清理；`tmp/andops` 与规范要求的 `tmp/aindops` 不一致，迁移窗口内用 `tmp/andops -> tmp/aindops` 临时别名让旧入口 Job 可收证。
- **理由**：三仓共享同一 home 根，只迁 andops 会把 myagent / mynewapi 的数据留在旧根，双根继续存在；worktree 的 `.git` 指针含绝对路径，必须 repair 不能裸 `mv` 后不管；tmp 属一次性域，搬运只会把垃圾带进新根。
- **备选与拒绝**：①整根 `mv ~/.andops/* ~/.aindops/`——同名冲突静默覆盖、worktree 指针断裂；②`rsync` 合并后直接删旧根——无祖先关系判定、无迁出仓归档，分叉时丢 ref；③只迁 andops、其他项目留旧根——不满足根收敛目标。

### D3 脏的 master 基准树不原样搬运，备份后在新根重建

- **选择**：`~/.andops/worktrees/andops/master` 保持现状直到迁移窗口；先 `git status --porcelain -uall` 与 `git diff --cached --stat` 取证、整树 tar 归档，再在新根按 `origin/master` 重建干净的 `~/.aindops/worktrees/andops/master`。重建前须机主确认，[禁止] `git clean -x` / `git restore` 无授权批量清、[禁止] `worktree remove --force`。
- **理由**：该树是旧 bare master 的检出点，6506 条 staged 删除使 `fetch origin master:master` 被 git 拒绝（`refs/heads/master` checked out at 该树），是 145127 与 12-05 两轮基线假拒的根因；原样搬入新根会把同样的假拒带过去，且新根 bare 无法完成基线对齐。
- **备选与拒绝**：①`git worktree repair` 后原样迁移——保留脏态与假拒根因；②先 `git clean` / `restore` 再迁——破坏性清空在无逐件授权下违反安全地板；③留在旧根不管——旧根变 symlink 后该树指向新 bare，状态悬空且仍占空间。

### D4 入口默认值与兼容期：`AINDOPS_HOME` 为准，旧名读一个周期

- **选择**：
  - 解析顺序 `AINDOPS_HOME` > `ANDOPS_HOME`（读时 stderr 告警一次）> `${HOME:-/root}/.aindops`；入口内新增单一 `resolve_aindops_home()`，`andops_tmp_root()` 只经它取根。
  - 一次性域与执行树快照段改为 `<home>/tmp/${NAMESPACE}`（本项目 `NAMESPACE=aindops`，与 `AGENTS-deploy.md:231` 对齐）；测试基座里的 `path18` 同步改 `tmp/aindops`。
  - `compose_machine_env` 的机器缺省键由 `andops_home` 改 `aindops_home`，使 Job env 注入 `AINDOPS_HOME=/root/.aindops`；`ANDOPS_*` 测试协议名（如 `ANDOPS_ALLOW_DIRTY`）不改。
  - 兼容期 = 一个部署周期：旧名 `ANDOPS_HOME` 读取、旧根 symlink、`tmp/andops` 别名三者同时有效；窗口结束由后续 change 移除（见 Workflow follow-up）。
- **理由**：与 CLI 先例同构，避免再来一套命名；测试可通过保留的旧名夹具继续验证兼容；旧分支入口默认旧根时，symlink 把写入落到同一物理根。
- **备选与拒绝**：①保留 `ANDOPS_HOME` 为唯一入口名、只改默认路径——改动小但活跃面继续用旧名，与已合并改名裁决和 CLI 相冲；②仅硬编码 `/root/.aindops` 不支持覆盖——破坏 `entry-contract.test.sh` 的 `WORK/home` 沙箱与多机复用；③直接删旧名读取——窗口内旧分支 / 机器域脚本断链。

### D5 与 F-187 的先后：先定根，后修点位；同周期可一并落地

- **选择**：本 change 先交付「单一根 + 默认值 + 根字面量」；`fix-target-face-probe-path` 在其后把点位推导切到同一根（同部署周期合并可接受）。F-187 在此期间保留的旧根探底仅作兼容窗口兜底，窗口结束后删除；本 change 不复制其 repo 探测协议、逐段 rc、`source` 三态等方案细节。
- **边界**：本 change 只动 `fetch_target_side` / `fetch_target_stashes` 的根字面量与 docstring，不动仓名派生与 ssh 解析；F-187 只在其上做点位与失败显式化。两 change 触碰同一文件，合并顺序 = D-47 先、F-187 后；若并行开发，F-187 分支需 rebase 到含本 change 的 HEAD 后再跑其目标机用例。
- **备选与拒绝**：①两 change 合并为一个——对象不同（根布局 vs 点位缺陷）、验收不同（机主迁移授权 vs 100 条目标机基线复核），合并会放大评审面且难以单独回滚；②F-187 先落地——其双根探底会被随后的根收敛重构一次，产生返工；③F-187 直接删旧根探底——兼容窗口内旧分支入口仍可能落旧路径。

### D6 迁移执行归属 = 机主授权的一次性执行单，不新增产品命令

- **选择**：迁移由人 / 机主在目标机执行，命令与验收写进 `tasks.md`；本 change 不新增迁移脚本、不新增 skill、不让既有 skill 自动搬根。执行前须机主确认（窗口、停机范围、基准树重建、tmp 清理）。
- **理由**：`norms/core/safety-redlines.md` §二 明确 [禁止] skill 操作目标机非 git 文件，搬 home 根属该红线外的一次性运维；写成常驻命令会给产品面增加一次性能力与长期维护成本；历史先例 `aind upgrade --home` 已是一次性设计并在后续版本移除。
- **备选与拒绝**：①在 `deploy.sh` 增 `migrate-home` 动词——一次性逻辑常驻入口，超出「入口 = 部署」职责；②新建迁移 skill——与安全地板冲突；③只在会话里手工敲命令、无落盘验收——不可复核，迁移失败无回滚依据。

## Risks / Trade-offs

- [旧分支入口默认 `/root/.andops`，窗口内继续写旧路径] → symlink 别名 + `tmp/andops` 别名各保留一个部署周期；窗口结束前逐个项目确认已升级。
- [基准树 6506 条 staged 删除含人工内容] → 先 tar + `git status` / `git diff --cached` 取证，机主逐项确认后才重建；拒绝 `git clean -x` / `--force`。
- [两仓 master 分叉 / 迁出仓有独有 ref] → 祖先关系判定，分叉即停交人；迁出仓整仓归档保留，tags 与缺失 heads 并仓前先列清单。
- [迁移期间三项目并发跑入口 / Job] → 迁移前冻结所有项目入口，确认无 Running Job 认领行与未收证域；机主闸门一次授权；首步重盘，不以 12-02 / 12-05 快照当现状。
- [备份空间不足或迁移半途失败] → 预检目标机剩余空间 ≥ 两根总和 + 20%；备份落 `/root/aindops-home-backup-<ts>/` 并记录 sha256；逐仓 / 逐树原子移动，任一步失败即停并按回滚段还原，[禁止] 边迁边删。
- [symlink 被某些消费方 `realpath` / 拒绝] → 入口先 `readlink -f` 解析；`du` 默认不跟 symlink；窗口内若某消费方不适配，统一以 `AINDOPS_HOME=/root/.aindops` 覆盖，不新增第三根；窗口结束删除别名。
- [tmp 896K 中含未归档证据 / 活跃域] → 先归档可留存证据到 `~/.aindops/evidence/<project>/`，再按年龄门与认领检查清理；不把 `tmp/andops` 整体搬入新根。
- [入口契约测试现全以 `ANDOPS_HOME` 为沙箱基座] → 保留旧名夹具作为兼容回归，新增 `AINDOPS_HOME` 基座与默认值断言；两套都跑，窗口结束再删旧名用例。
- [与 F-187 同文件冲突] → 合并顺序 D-47 → F-187；F-187 rebase 后重跑其单测与目标机三面；[禁止] 在同一代码块并行改根字面量与仓名探测。
- [myagent / mynewapi 入口未升级，仍写旧根] → 别名窗口覆盖；将其升级登记为 follow-up，不在本 change 伪造「三项目已统一」。

## Migration Plan

**机主授权（2026-12-06）**：完整迁移到目标机 `10.126.126.1`（115）；迁移窗口、停机范围、基准树重建与 tmp 清理仍按本计划前置闸门逐项确认后执行。

**前置闸门**：机主确认迁移窗口与停机范围；三项目入口无运行中 Job / 未收证域；目标机剩余空间足够；记录旧根 / 新根的 `du -sh`、三仓 `master` 尖端与 tags、`worktree list`。

1. **冻结与重盘**：停 andops / myagent / mynewapi 的入口写动作；`ssh` 重列 `repos/`、`worktrees/`、`tmp/`、用户级文件与 `du`；与 D-47 基线差异逐项记入迁移报告。
2. **全量备份**：`tar` 两个根到 `/root/aindops-home-backup-<ts>/`（old-root.tar / new-root.tar），记录 `sha256` 与文件数；备份校验失败即停，零写动作。
3. **预清理**：经 `aind-feature-discard` 回收已合并 / stale 目标机树（12-05 已清 9 棵，重盘复核）；归档 tmp 证据；清理未过年龄门或仍有认领的对象留原处并记因。
4. **并仓**：逐项目按 D2 选保留仓；`mv` 或 `git fetch` 并 tags / 缺失 heads；迁出仓归档；`git -C <new-repo> rev-parse master` 与备份记录一致。
5. **迁树**：迁在用 worktrees → `git worktree repair <新路径>` → `git worktree list` 路径复核；基准树按 D3 在备份授权后重建；`tmp/andops -> tmp/aindops` 别名建立。
6. **切别名**：旧根剩余空壳移入备份目录，`ln -s /root/.aindops /root/.andops`；`readlink -f` 两路径一致；旧根下不再产生新物理目录。
7. **验收**：目标机 `deploy.sh check --json` 为 pass；以一次性分支跑 `up` / `recycle` 幂等烟测；三仓 `worktree list` / tags / `installs.json` / evidence 与备份清单对账；`du` 只见一个物理根（别名不跟随）。
8. **兼容窗口**：保留 symlink、旧名 `ANDOPS_HOME` 读取、`tmp/andops` 别名各一个部署周期；窗口结束由后续 change 移除（见 tasks 的 Workflow follow-up）。

**回滚**：任一验收失败即停入口；删除 symlink；按备份 tar 还原 `~/.andops` 与 `~/.aindops` 两份物理根；以 `AINDOPS_HOME=/root/.andops` 跑旧入口做烟测；若本 change 已合并，数据回滚与代码回滚相互独立——数据先还原，必要时 revert 本 change 并重部署。回滚记录（触发点 / 还原清单 / 烟测结果）[必须] 入迁移报告，[禁止] 在未验证还原前删除备份。

## Open Questions

无。目标根已按产品改名方向定为 `~/.aindops`；2026-12-06 机主已授权完整迁移到 `10.126.126.1`（115）；迁移窗口、基准树重建与 tmp 清理属执行期机主闸门（Migration Plan 前置条件），不构成规划期待裁决项。
