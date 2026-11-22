# Design：指纹口径可观测与判定器绑定

动机见 `proposal.md`「Why」；本文件只写「怎么改」。

## Context

- **证据寻址模型 B**：判定只认 `summary.json` 的 `code_fingerprint`（`worktree_merge_check.py:11-27`），目录名仅组织标签。证据由入口写：`deploy/deploy.sh:359` 调用 `code_fingerprint` 现算、`:411` 落 `summary.json`、`:434` 落 markdown 报告行。
- **判定器可从工作区加载**：`deploy.sh:352-357` 把 `skills/_shared` 插入 `sys.path` 后 import；判定器自身不校验身份。
- **完整性三态已存在**：`completeness_verdict`（`:1180`）产出 `undecidable / incomplete / complete`，只按 tasks 勾选计数。
- **约束**：本 change 自身触碰门禁规则文件集 → 会被自己的门禁判「证据过期」，必须自备 bootstrap 出口；本仓不设 specs（`AGENTS.md` §六.9）。

## Goals / Non-Goals

**Goals:**
- 口径（排除面 + 算法）成为证据的一等字段，判定可回答「不可比」而非「缺失」。
- 改门禁的 change 有唯一合法准入路径，且路径本身可审计。
- 判定器判决可归因到具体 blob（不是「某工作区文件」）。
- 同一分支在「工作树直读」与「`--ref` 读」两种口径下结论一致。

**Non-Goals:**
- 不改证据寻址模型（仍按 fp 寻址）、不改「层 × 被测单位」模型。
- 不重写历史证据、不为旧证据做离线补算。
- 不动 `allowed` 的 pass/fail 语义（三态是诊断增量，不是新门）。
- 不在本次引入规则集溯源哈希（F-57 对象，暂缓中）。

## Decisions

### D1 口径标识 = 规范化哈希（`fingerprint_scheme`）

`scheme = sha256(canonical({"algo": "sha256-ls-tree-v1", "excludes": sorted(excludes)}))[:12]`。

- 理由：改排除面或改算法**自动**变 scheme，不依赖人记得改版本常量；两端（入口写入 / 判定现算）共用同一函数，杜绝漂移。
- 替代否掉：手写 `scheme_version` 常量——历史上正是「写死常量 + 忘记升版」不可靠。
- 落点：`code_fingerprint` 旁增 `fingerprint_scheme(excludes, algo)`；`deploy.sh:411` 的 summary 增字段；`evidence-contract.md` 增字段定义。

### D2 门禁比较三态

`compare(evidence_scheme, current_scheme, evidence_fp, current_fp)` →

| 结果 | 条件 | reason 要求 |
|---|---|---|
| `comparable` | scheme 相等且 fp 相等 | 无 |
| `incomparable` | scheme 不等 | [必须] 打印双方 `scheme` 与 `fp` 前 7 位；[禁止] 记「未执行」 |
| `missing` | 证据不存在，或证据无 `scheme` 字段（旧件） | 「未记录口径，需重取证」 |

- 理由：三态把「没跑」与「跑了但口径不同」分开，事后可复核。
- 旧证据归 `missing` 而非 `incomparable`：无 scheme 等于无法证明可比，保守侧必须重取证。
- 落点：`_evidence_result`、`checks_status`、`layer_status`、`_absent_reason` 四处等值判定统一走 compare；`resolve_evidence` 的 diag 增 `incomparable`（首个不可比候选的 scheme + fp）与 `no_scheme` 计数，使「有证据但不可比」与「没证据」在报告里可区分；三态语义写 `evidence-contract.md` §二（`gate-contract.md` 属 `worktree_gate.py` 契约，不改）。

### D3 gate-changing change 的 bootstrap 通道

触发：change 携带的 diff（merge-base(review_base, HEAD)..HEAD ∪ 未提交 / 未跟踪）触碰门禁规则文件集**四项闭集**（引擎常量 `BOOTSTRAP_RULE_FILES`）：`skills/_shared/worktree_merge_check.py`、`skills/_shared/references/evidence-contract.md`、`skills/_shared/references/gate-rubric.md`、`skills/and-feature-qualify/references/verify-standards.md`。

流程（四步，缺一不可）：

1. **按分支口径判一次**：准出时以 feature 分支 HEAD 的 fp 判本轮证据；
2. **双指纹留痕**：报告与证据同时记「分支口径 fp」与「master 口径 fp」，标记 `bootstrap: true`；
3. **master 侧复核**：合并后由 admit 在 master 重跑同一判定，结果落收口报告；
4. **标记失效**：本 change 只产**触发判定与 `bootstrap` 字段**（advisory，含 `required` / `touched` / `reason`）；双指纹留痕由准出流程落地（演示件已产 `test-reports/bootstrap-judgement.json`），归档后该标记随 change 失效、不进入后续判定。

- 理由：自指无法在单次判定内解开；「先试跑一次 + 事后 master 复核」是唯一既放行又可审计的路径。
- 替代否掉：全局「跳过门禁」开关——不可审计、会被滥用。
- 边界：bootstrap **不豁免**层证据义务，只解锁「口径自指」这一项。

### D4 判定器绑定 HEAD

`judge` 入口自校验：判定器文件内容（统一换行后）vs `git show HEAD:<rel>`；不等 → `allowed=false`，reason = 「判定器与 HEAD 不一致（工作区内容 ≠ HEAD blob）」——要求先提交判定器改动或复核其判决影响。

- 只校判定器**自身文件**，不校全仓：开发期动其它文件不应致红。
- **校验边界**：仅当被判定目录与判定器同处一个 git 仓库时才校验；被判定目录非 git（测试面 / 未安装环境）或跨仓库 → fail-open 不阻断，避免 tmp 与多仓场景误红。
- 理由：F-67 的判决面风险只在判定器自身；全仓校验会制造噪声并拖慢判定。
- `deploy.sh` 只消费 `fingerprint_scheme()` 写证据，不复制判定逻辑（同一权威被两边调用）。

### D5 迭代形态读取 ref 化

增 `read_iter_form_at(dirpath, iteration, ref)`（复用 `_read_at :186` 的 `git show` 读法）；`read_iter_form(dirpath, iteration)` 降为 `read_iter_form_at(..., ref="HEAD")` 包装；`judge` 内 `_pure_exempt_now` / `_pure_doc_exempt_now` 传同一 `ref`。

- 理由：`docs_triad_multi` 已 ref 化，形态未跟上，造成同分支两套结论。
- 落点：`read_iter_form_at` 定义处（复用 `_read_at`）、`read_iter_form` 兼容包装、judge 的 `declared` 读取点、`_pure_doc_exempt_now` 的 ref 传递（行号随文件演进，不写死）。

### D6 完整性第 3 项增窗口类

`tasks.md` 行尾标注（优先）：`<!-- window -->` = 窗口内任务、`<!-- cross-domain -->` = 跨域交接；无标注时引擎派生：任务正文命中目标机 / 机器域关键词（`目标机`、`101`、`machines/`、`provision`）即跨域。

`completeness_verdict` 增量字段：`window`、`cross_domain` 计数；`verdict` 增两态：

| verdict | 条件 | 处置 |
|---|---|---|
| `windowed` | 全部未完成项均为 `window` | 放行，记「本轮窗口内闭环」 |
| `cross-domain` | 存在 `cross-domain` 项 | 记 `not_executed` + 交接留痕（不阻断） |

- 理由：显式标注优先、派生兜底；判据写进 `gate-rubric.md` §三 由 AI 复核，避免被滥用。

## Risks / Trade-offs

- [自指顺序写反 → 本 change 被自己拦死] → tasks 顺序固定：先 D1/D2 再 D3，bootstrap 生效后才准出。
- [历史证据全部转 missing → 短期重取证成本] → 接受一次性代价；迁移期在报告标注「口径新增首轮」。
- [判定器自校验在开发期频繁红] → 预期行为（正是 F-67 目标）；只校自身文件把噪声压到最小。
- [每次判定多一次 `git show`] → 毫秒级，可接受；用常量缓存单次进程内结果。
- [窗口类被滥用为「跳过门禁」] → 标注要求 + gate-rubric AI 复核 + 报告留痕；不自带任何豁免层证据的能力。

## Migration Plan

1. 提交 D1+D2（scheme + 三态）→ 旧证据判 `missing`；
2. 提交 D4（判定器自校验）→ 判定身份可审计；
3. 提交 D3（bootstrap）→ 本 change 自身准出；
4. 合并后 master 复核、归档失效；
5. D5 / D6 可独立提交（不依赖 1-4 的时序）。

回滚：单点回滚各提交即可；scheme 字段无 scheme 的旧证据仍走 `missing`，回滚后行为退化但不产生假绿。

## Open Questions

- scheme 算法升级到 v2 时旧证据处置（重取证 vs 兼容读）——留待 v2 出现时裁决，不影响本次决策。
