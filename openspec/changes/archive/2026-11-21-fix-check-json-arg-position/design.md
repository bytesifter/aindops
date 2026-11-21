# Design：fix-check-json-arg-position

## Context

动机与台账承接见 proposal.md 的 Why；此处只记现行树事实与约束。

- **缺陷形态**（worktree 现行行号）：入口主解析器（`deploy/deploy.sh:1818-1827`）遇 `--layer|--env|--app|--ns` 即 `break`（`deploy/deploy.sh:1823`）——`--json` 若排在 `--env` 之后，`AM_JSON` 永不置位（公共段仅初始化 `AM_JSON=0`，`deploy/deploy.sh:1814`）；`verb_check`（`deploy/deploy.sh:505`）无参数扫描循环，就地判定行 `[ "${AM_JSON:-0}" = "1" ] || [ "${1:-}" = "--json" ]`（`deploy/deploy.sh:522`）只认首参精确匹配。标准形态 `check --env <env> --json` 到达 verb 层的剩余参数为 `--env <env> --json`（`$1`=`--env`）→ 判定双落空 → 静默走文本通道（就绪时 stdout 零输出，与退出码 0 并存，最不易察觉）。
- **仓内先例**：`verb_recycle` 在自身参数循环内置位兜底（`deploy/deploy.sh:1594-1602`，兜底行 `deploy/deploy.sh:1599` 注释点名「主解析器遇 --ns/--env 即 break」）——台账落地计划列指名同款形态。
- **消费面两形态并存**：标准形态 `check --env <活跃环境> --json`（`skills/and-feature-qualify/references/verify-standards.md` §六 ensure-ready，[必须] 条款）与首位形态 `check --json --env <env>`（`skills/_shared/scripts/env-ready/check.sh:312`）；e2e 演练以 `check --json` 调用（`deploy/deploy.sh:1303`）。
- **契约测试现状**：`deploy/tests/entry-contract.test.sh` 的 (3) 组（check 就绪读面）在 kubectl 分支内、离线环境整体 SKIP（`deploy/tests/entry-contract.test.sh:1168`），不能承载位序断言；离线组已有 PATH 桩基建（(5)/(12)/(13) 组 `PATH="${STUB}:${PATH}"` 注入），组号已用到 (15)。

约束：本 change 保持一行修 + 契约断言最小面（台账 F-91 落地计划列）；`deploy/README.md` 为入口契约权威（proposal Impact 上游引用节）。

## Goals / Non-Goals

**Goals:**

- `--json` 位序无关：标准文档形态 `check --env <env> --json` 产出就绪读面单对象 JSON（`overall` / fail 必带 `reason`，键集契约不变，判据 `norms/AGENTS-deploy.md` §三）。
- 契约断言离线确定可复跑：标准形态红→绿 + 首位形态回归守卫 + 源码形态守卫（防回潮）。
- 修复形态与 `verb_recycle` 兜底同款（verb 层一处循环，动词私有参数不外溢到主解析器）。

**Non-Goals:**

- [禁止] 扩做其他动词的参数面重构：`test` / `wait` / `up` / `build` / `smoke` / `prune` 的参数面一律不动（`verb_recycle` 已自洽，仅作形态先例引用）。
- 不改主解析器公共缝：`--env` 即 `break` 是 recycle / wait 同款依赖的既有缝，动它即全动词面越界（超出最小面）。
- 不改 `check` 就绪判定逻辑与 JSON 键集（`overall` / `reason` / `host` 语义不变，`norms/AGENTS-deploy.md` §三 就绪读面契约）。
- 不动消费方：`verify-standards.md` §六 ensure-ready 已按标准形态写（本 change 是入口补齐对齐）；`env-ready/check.sh` 首位形态行为不变。

## Decisions

- **D1 verb 层全参数扫描兜底，镜像 `verb_recycle` 形态**（备选①改主解析器 / ②就地判定改扫描 `"$@"`）：`verb_check` 顶部增 `while/case` 循环——`--json) AM_JSON=1; shift`（兜底置位，附同款注释点名主解析器 break 缝）、`--env) shift 2`（跳过标准形态的环境取值）、其余 `die "check：未知参数 $1"`。理由：与仓内先例同款（台账指名），动词私有参数归 verb 层（主解析器只留公共参数缝），未知参数 fail-fast 消灭静默吞参（静默降级正是本缺陷的成因形态）。备选①被否：`--env` 属动词私有参数，主解析器 break 是 recycle / wait 同样依赖的公共缝，放开影响全动词面；备选②被否：保留旧首参判定即留下第二判定源，且不解析 `--env` 取值，静默形态残留。
- **D2 契约断言三层覆盖，新开 (16) 组离线化**（备选：并入 (3) 组 / 仅源码守卫）：(3) 组在 kubectl 分支内、离线环境整体 SKIP，承载不了位序断言——复用 (5) 组 PATH 桩基建，为 `verb_check` 调用面补桩档位（裸 `kubectl get ns` + registry tags `curl` + runner 镜像引用来源），断言：**(16-a)** 标准形态 `check --env test --json` → stdout 为单对象 JSON（`overall` ∈ pass/fail；fail 档 `reason` 非空）；**(16-b)** 首位形态 `check --json --env test` 等价（回归守卫）；**(16-c)** 源码形态守卫（grep 全参数扫描循环形态，回潮即红，先例 (14-h)/(15-b)）。红判据：修复前 (16-a) 零输出必红（复现缺陷本体），(16-c) grep 0 命中先红。备选「并入 (3) 组」被否：会把它拖进 kubectl 依赖，离线环境失去确定性；备选「仅源码守卫」被否：形态守卫只锁实现形态，不证明行为契约（直测 ≠ 链路，F-27 先例教训）。
- **D3 文档同步取 `deploy/README.md` 动词表 `check` 行一行**（备选：豁免声明）：入口契约权威现行只写 `check --json`（`deploy/README.md` 动词表），与消费方标准形态存在文档缝；补注「标准形态 `check --env <env> --json`、`--json` 位序无关」一行，使权威面与行为面一致（上游同步义务判据 `norms/AGENTS-project.md` §6.3）。备选「豁免不改」被否：README 是 proposal 声明的上游，标准形态在权威面留白即留缝，一行成本消灭之；映射表（`norms/AGENTS-docs.md` §三）无命中行，此为最小显式同步而非映射义务。

## Risks / Trade-offs

- [`verb_check` 未知参数从静默忽略改 die（fail-fast）] → 已核当前消费面：e2e 演练 `check --json`（`deploy/deploy.sh:1303`）、`env-ready/check.sh` 首位形态、治理轮 `check --env test` 文本形态均不含未知参数，无破坏面；形态与 `verb_recycle` / `verb_smoke` 现行一致。
- [桩面扩展若与真实 kubectl / curl 形态漂移 → 假绿] → 桩只接管 `verb_check` 触达的调用面并在 (16) 组头注明形态出处（(5) 组「桩数据形态样例出处」同款纪律）；真实集群路径仍由 (3) 组既有集群场景覆盖（键集契约不变），桩绿 + 集群场景双层。
- [`AM_JSON` verb 层兜底与主解析器双通道并存] → 既有先例形态（`verb_recycle` 同款），幂等置位无副作用（主解析器先置位时循环重复置位等价）；不收敛为单通道是「最小面」的有意取舍。

## Migration Plan

(16) 断言先红（零输出复现缺陷）→ `verb_check` 一处循环转绿 → `bash deploy/tests/entry-contract.test.sh` 全绿（(3)/(5)/(14)/(15) 组既有断言不受牵动）→ README `check` 行一行同步。回滚：单 merge revert（行为面回退即回旧缺陷形态，无数据态与声明面牵连）。
