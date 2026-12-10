# Design

## Context

- **`static_checks` 机制现状**：声明面为 `deploy/project.yaml`（schema 见 `norms/flow/AGENTS-deploy.md` §10.1，受限解析：两空格列表、`name`/`cmd`/`unit` 四空格键、禁锚点 / 流式 / 多行折叠、禁重名）；执行面为 `deploy.sh test --layer static`（逐项在绑定单位的载体上跑 `cmd`，cwd = 整棵源码树）；证据为 `latest/checks/<name>.json`（`{name, unit, cmd, rc, code_fingerprint, fingerprint_scheme, ts}`）；门禁判定 `checks_status()` 四态——`pass` / `fail(rc≠0)` / `not_executed(无证据)` / `stale(指纹或口径不符)`，非 `pass` 全部进 `reasons` 阻断。键缺失时只记一条 note、不阻断（声明驱动）。
- **当前声明面**：`deploy/project.yaml` 只声明了一条 `shell-syntax`（`bash -n` 语法检查）。
- **六检查器现状**（本机实测，rc / 耗时）：
  - `check_norms`：`rc=0`，0.8s（**位置参数必需**，`python3 ... check_norms.py .`；无参 `rc=2`）
  - `check_norm_map`：`rc=0`，0.1s；`check_core_snapshot`：`rc=0`，0.1s；`check_docs`：`rc=0`，0.1s
  - `check_skill_copy_sync`：`rc=0`，2.4s
  - `check_skill_contracts`：**`rc=1`**，2.7s —— 2 处退役词 `roadmap` 命中命名史注记（`norms/core/AGENTS-glossary.md:63`、`skills/aind-workitem-register/references/ledger-standards.md:51`），由 `3657e8bb`（2026-12-09）引入，master 上即红、未登记台账。
- **旧名守卫现状**：`old_name_hits()` 按「前后非 `[a-z0-9-]`」整词边界扫活跃面（`norms/` / `skills/` / `docs/` / 根 `AGENTS.md` 等），无「反引号提及豁免」；`allow` 是**文件级**豁免（path + reason）。
- **e2e 取证现状**：`deploy.sh` e2e 分支用 `e2e_step` 逐动词执行（build → up → check → smoke → recycle ×2 → entry-contract），`drc` 聚合；`evidence_emit` 支持可选 `timing` / `parallelism`（从全局变量注入），但 e2e 调用只传 6 个参数 → `summary.json` 无 `timing`、无步骤事实；`runs/` 留档闭集为 junit / rc / suites.rc / summary.json，日志类不入。
- **计划通过标准现状**：`norms/flow/AGENTS-test-flow.md` §1.1 只要求「先于实现」，未要求以证据根可寻址判据陈述；`2026.11.26-align-norm-four-layers` 的 `test-plan.md:30`（systest = 六检查器逐个 exit 0）与 `:31`（e2e = 夹具迁移演练）即此口径下的产物，与该轮实际证据（29 个 shell 套件 / 部署域全动词演练）不指认。

## Goals / Non-Goals

**Goals:**

- 六检查器成为**声明驱动、证据可寻址、门禁可判**的静态检查项（证据带代码指纹，红即阻断）。
- 迭代测试计划的「通过标准」以证据根判据陈述，跨轮可机械对齐。
- e2e 证据可复算：补 `timing` 与逐动词 `steps`，不再只有整包 1 例的结论。

**Non-Goals:**

- 不扩 `systest/summary.json` 塞检查器结果（避免第二套检查器口径，破坏 §2.4 的测试/静态分工）。
- 不为「原始件完整性」引入零消费者的日志类文件。
- 不给旧名守卫加全局「提及豁免」；不梳历史证据；不改旧计划正文。

## Decisions

### D1：通道选择 —— 走既有 `static_checks`，不扩 `systest` 证据

**选**：把六检查器逐项声明进 `deploy/project.yaml` 的 `static_checks`。

- 备选①「扩 `systest/summary.json` 增检查器字段」→ 否：`§2.4` 明文要求静态检查与测试层**各自独立成证据、独立判定**，把检查器塞进层证据会造第二套口径，且 `counts` 五桶语义被污染。
- 备选②「新增 `checkers` 报告类型 / 独立证据面」→ 否：要同步 schema、consumers、登记链，超出本 change 主题；既有 static 证据面就是为这类检查设计的。
- 备选③「只把结果写进 apply 期 `closeout-assertions.md`」→ 否：这正是缺陷本体（仅引 tasks 任务号、无指纹绑定、门禁不可见）。

### D2：六项声明内容

| name | cmd | unit |
|---|---|---|
| `check-norms` | `python3 skills/_shared/tests/check_norms.py .` | `aindops` |
| `check-norm-map` | `python3 skills/_shared/tests/check_norm_map.py` | `aindops` |
| `check-core-snapshot` | `python3 skills/_shared/tests/check_core_snapshot.py` | `aindops` |
| `check-skill-contracts` | `python3 skills/_shared/tests/check_skill_contracts.py` | `aindops` |
| `check-docs` | `python3 skills/_shared/tests/check_docs.py` | `aindops` |
| `check-skill-copy-sync` | `python3 skills/_shared/tests/check_skill_copy_sync.py` | `aindops` |

- `unit` 统一 `aindops`：其 `carrier = shared-runner`，镜像含 `python3` 与 PyYAML（unit 层已运行 `test_check_skill_contracts`，该文件 `import yaml`，镜像具备）。
- 用 `python3` 而非 `python`：容器内 `python` 不保证存在。
- `check_norms` 必须带 `.`（无参 `rc=2`，会被门禁判 `fail` 而非「没配置」）。
- 声明形状须合规（两空格列表 / 四空格键 / 禁锚点流式折叠 / 重名禁止），否则 `static_checks_of()` 直接 fail-closed。

### D3：前置修红（A1 方案：改写注记、指到台账）

- 改两处为「英文旧名见 `norms/core/retired-names.yaml`」，保留中文旧词「里程表」与 change 名 `add-workitem-roadmap-model`（后者带连字符前缀，边界正则 `(?<![a-z0-9-])roadmap(?![a-z0-9-])` 不命中）。
- 备选 A3「给两文件加 `allow` + reason」→ 否：`allow` 是文件级，给 glossary 开口等于关掉整份 glossary 的旧名检测；为一个句子开洞不值。
- 备选 C「给守卫加反引号提及豁免」→ 否：会漏掉「真·活跃使用写在反引号里」的场景，且该口径变更属守卫主题（另批）。
- 台账里的 `roadmap` 条目 **不是新增**，本就在（`retired-names.yaml:99-101`，`old: roadmap / new: charter / since: 2026-11-12`）；它的用途是**充当守卫的禁用词源**（`add-workitem-roadmap-model` 落地时曾一次拦截 31 处），所以不能让注记在活跃面复述它。
- 验收：`check_skill_contracts` `rc=0`；`.dsh/skills/aind-workitem-register/references/ledger-standards.md` 同步。

### D4：通过标准判据落 `AGENTS-test-flow.md` §1.1

在「团队增量」清单内新增一条：

> **通过标准以证据根可寻址判据陈述**：迭代 `test-plan.md` 的「通过标准」[必须] 写成可机械寻址的判据（层 × 被测单位 × 计数 / `checks/<name>` 的 rc / 明确阈值），[禁止] 只写叙述性演练描述；计划与实际执行偏离时 [必须] 走偏差记账并**追加更正注记**，[禁止] 回改正文。

理由：`F-167` / `F-168` 的共同根因是计划文本不可寻址；把判据写成「能指到 `summary.json` / `checks/*.json` 的东西」，跨轮对齐就不再靠 assess 人工解释。

### D5：e2e 取证补 `timing` + `steps`

- `deploy.sh` e2e 分支取 `submit_ts` / `terminal_ts`，调用前设 `EVIDENCE_TIMING_JSON`（与同步层路径同构）。
- `e2e_step` 记录逐动词 rc：维护 `E2E_STEPS` 串（`build=0 up=0 check=0 smoke=0 recycle=0 recycle_reentry=0 entry-contract=0`），`recycle` 两次分别记名。
- `evidence_emit` 增**可选第 10 参** `steps_json`，写入 `summary["steps"]`（键 = 步骤名，值 = rc）；既有 9 参调用不变，向后兼容。
- 计数口径不变（整包 1 例）；`steps` 不进 `counts` 五桶。

### D6：原始件口径成文

`norms/flow/AGENTS-test-flow.md` §1.2 的 `runs/` 留档闭集**不变**（junit / rc / suites.rc / summary.json，日志类不入）；新增一句：e2e 的步骤事实记入 `summary.json` 的 `steps`（机器读面），[禁止] 为「原始件完整性」引入零消费者的日志类文件。理由：`F-32` 已确立「仅机器可消费原始件」；「可复算」由 `steps` + 指纹 + `timing` 承担。

### D7：旧计划更正注记（偏离类）

- `dev-notes/feature/2026.11.26-align-norm-four-layers/test-plan.md` 的 `:30` / `:31` 各自之后追加一行 `> 更正（2026-12-09）：「通过标准」的层位 / 内容口径与实际执行不符，实际取证见 <证据路径>；锚定口径见 `norms/flow/AGENTS-test-flow.md` §1.1`。
- **不改正文**：正文是「当时怎么计划的」这一事实记录。与 change `closeout-report-conformance` 中 F-45 的就地修正区分——那是同文件内部矛盾（笔误），这是计划与实际偏离。

### D8：守卫用例（`deploy/tests/entry-contract.test.sh`）

- (a) 六项声明可解析，且 `unit` 均在 `test_units` 中；
- (b) 声明后无证据 → `judge` 的 `per_check` 记 `not_executed`、`reasons` 含检查名；
- (c) 证据 `rc≠0` → 记 `fail`；
- (d) e2e `summary.json` 含 `timing` 与 `steps`，`steps` 键覆盖演练动词。

## Risks / Trade-offs

- **[声明即硬门禁，跨在途生效]** → 合入 master 后所有在途 worktree 同步即继承；缓解：本批先自证六项绿（含修红），proposal 与准出报告写明连带影响，首个受影响轮次留痕。
- **[检查器在 master 变红会卡所有合并]** → 这是设计意图（每次合并前暴露，而不是 apply 期人工自查）；缓解：红项当场修，不积压。
- **[六 Job 拉长准出耗时]** → 本机单跑 0.1–2.7s，pod 启动为主；本轮先串行，若实测超目标再另立 change 并行化。
- **[e2e `steps` 与演练脚本耦合]** → 用既有 `drc` 累加点，不改演练内容与顺序；步骤名变化时须同批改用例。
- **[runner 镜像缺 PyYAML]** → unit 层已跑 `test_check_skill_contracts`（`import yaml`），镜像具备；若某轮缺失，该项 `rc≠0` 会被门禁记因，不会静默。
- **[与 F-146 批并行]** → 我们只声明不改 `check_norms.py`；其行为变化会让旧证据 `stale`，正常重跑，无文件冲突。

## Migration Plan

1. 修红：改写两处注记 + `.dsh` 副本 → `check_skill_contracts` `rc=0`；
2. 声明六项 → `test --layer static` 产出 6 份证据 → `worktree_merge_check --dir .` 的 `per_check` 全 `pass`；
3. e2e 取证扩展 → 一次 e2e run 产出含 `timing` / `steps` 的 `summary.json`；
4. 规范增条 + 旧计划两行更正注记 → `check_norms` `rc=0`；
5. 守卫用例 → `entry-contract.test.sh` 全绿；
6. `.dsh` 副本同步 → `check_skill_copy_sync` 0 不一致。

回滚：删 `static_checks` 六项即回到「未声明不阻断」；e2e 的 `steps` / `timing` 为可选字段，去掉传参即回旧证据形态（旧证据仍可被门禁读）。

## Open Questions

（无）
