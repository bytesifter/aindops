# Tasks

> 执行机 POSIX shell 取 `.opencode/exec-env.local.env` 的 `POSIX_SHELL`（本机为 Git Bash）；下述命令以 `$SH` 代指。
> 单元测试约定：`tests/*.test.sh` 自包含、失败=0 方为通过。

## 1. 归属判定升维（floor.lib.sh）

- [x] 1.1 把 `fl_owner_of()` 升为按 `(机制, 操作, 目标)` 判定的对象归属函数（保留现有路径分支语义不变，新增按机制解析的分支）；`fl_guard` 的**外部签名不变**（仍为 `mech op target [intent]`），确保既有调用方与测试无需改签名。验证：`$SH -n skills/and-machine-manage/scripts/lib/floor.lib.sh` 通过，且 `$SH skills/and-machine-manage/tests/floor.test.sh` 全绿（路径对象零回归）。
- [x] 1.2 为路径分支补齐四态（machine / app / branch / unknown）正反例，锁定升维前的既有行为。验证：新增用例通过，`$SH skills/and-machine-manage/tests/floor.test.sh` 失败=0。
- [x] 1.3 在 `floor.lib.sh` 头部注释写明新不变量「G1 必须能判定机制闭集可表达的每个 `(机制, 操作, 目标)`」。验证：注释可检索到该句，且 `$SH -n` 语法通过。

## 2. 非路径对象归属规则 + 声明面清单

- [x] 2.1 实现 `runtime:rmi` 的镜像引用判定：`sha256:<digest>`（无 tag）判机器域；带 tag（`<REGISTRY>/…`、`127.0.0.1:5000/…`、`docker.io/…`）判应用域。验证：新增正例 `sha256:…`→`machine`、反例两种带 tag→`app`，`$SH skills/and-machine-manage/tests/floor.test.sh` 全绿。
- [x] 2.2 实现 `cluster:delete-ns` 的命名空间判定：叠加运行时自省（`kubectl get ns` + 套件供给基线集合）——非活动且非基线 → 机器域（无主孤儿）；基线或活动 → 应用域；取不到集群锚 → 未归类。验证：单测覆盖三态；`$SH skills/and-machine-manage/tests/invariants.test.sh` 无回归。
- [x] 2.3 新增机器作用域清单声明面键 `MACHINE_SCOPE_UNITS` / `MACHINE_SCOPE_PACKAGES`（`machines/<machine>.env`，机器层非密），并实现 `service:stop` / `service:disable` / `package:purge` 的单元 / 包判定：清单内 → 机器域；清单外或清单缺失 → 未归类。验证：单测覆盖「清单内 / 清单外 / 清单缺失」三态，`$SH skills/and-machine-manage/tests/floor.test.sh` 全绿。
- [x] 2.4 清单缺失时留下**显式原因的可观测记录**（不静默拒绝、不静默放行）。验证：临时移除清单键后跑一次判定，输出含显式「清单缺失 → 未归类」原因；恢复清单键后判定回正常态。

## 3. 单一权威：观测面与执行面共用判定

- [x] 3.1 删除 `scripts/observe/observe.sh` 中自带的镜像分类硬编码（`sha256:* -> machine`），改为调用与 `act` 共用的判定函数；观测面只采证据。验证：对 `101` 跑 `observe --json`，其镜像项的 `owner` 与同对象在 `act` 判定下的 owner 一致。
- [x] 3.2 新增观测↔执行一致性用例（同一对象两面 owner 必须相同），锁死「规则只有一处」。验证：新增用例通过；破坏共用（人为让观测改判）时该用例失败，反证有效。
- [x] 3.3 回归观测只读性（本 change 不得让观测引入写动作）。验证：`$SH skills/and-machine-manage/tests/observe-readonly.test.sh` 失败=0。

## 4. 行为标准与意图文本

- [x] 4.1 在 `references/machine-standards.md` §五 G1 写明两条：判定维度放宽 **≠** 归属放宽（未归类仍拒）、机制闭集全覆盖不变量。验证：文档可检索到该两条，且 `$SH -n` 无涉及、`openspec validate align-machine-image-reclaim-guard` 通过。
- [x] 4.2 在 `references/machine-standards.md` §七 判定循环中补非路径对象（镜像 / 命名空间 / 单元 / 包）的判定步骤，覆盖机制闭集全部对象类型。验证：§七 逐条覆盖四类非路径对象，人工核对无遗漏。
- [x] 4.3 在 `references/intents.md` 明确非路径对象的 `target` 形态（镜像引用 / 命名空间 / 单元 / 包），使意图表里的示例命令与实现一致。验证：在 `101` 按意图表执行一次孤儿回收示例（`act --mech runtime --op rmi --target sha256:… --intent orphan --yes`），不再被 G1 以「未归类」误拒。

## 5. 不变量守卫：机制闭集全覆盖（确定性校验）

- [x] 5.1 新增守卫测试：遍历 `act.sh` 的 `MECH_OPS` 表，断言每个 `机制:操作` 组合都能返回**显式四态之一**，且 `unknown` 只能来自规则判定的未归类、不得来自「判定函数不认识该机制」（含无 target 的 `cluster:reset`）。验证：新增测试通过；临时在 `MECH_OPS` 加一个假机制时测试失败，反证有效。
- [x] 5.2 使全部 `and-machine-manage` 单元测试可一条命令跑完并在本机为绿。验证：`for f in skills/and-machine-manage/tests/*.test.sh; do "$SH" "$f" || exit 1; done` 退出码 0。

## 6. 部署副本同步与端到端复验

- [x] 6.1 同步部署副本 `.opencode/skills/and-machine-manage/**`（源仓库自举，不改 `.opencode/` 之外的生态 skill）。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 通过。
- [x] 6.2 端到端复验（`101`）：悬空镜像经 `act --mech runtime --op rmi --target sha256:… --intent orphan --yes` **放行并回收成功**（回收前后 `observe` 计数下降），且 `runtime:prune` / `service:vacuum-journal` / `fs:rm` 三条既有路径无回归。验证：`act` 输出 PASS（G6 留痕字段齐备），`observe` 前后对比显示悬空镜像数下降、其余候选无异常新增。
- [x] 6.3 端到端反例（安全边界不退化）：带 tag 的应用镜像与活命名空间在 `act` 下仍被拒。验证：对任一 `<REGISTRY>/…` 带 tag 镜像执行 `act runtime rmi`，输出 `DENY|G1`（非 PASS），且目标对象未被删除。
