# 派发报告：文章与对外文档批（2026.11.29-converge-article-docs）

## 入口指纹

- branch：`master`（锁定 / 建树段）→ `feature/converge-article-docs`（迁入后）
- worktree：`D:\code\andops`（与 `git rev-parse --show-toplevel` 一致）→ `.agents/worktrees/converge-article-docs`
- host：`LAPTOP-54A5IK37`（DSH Web GUI `127.0.0.1:19458`）
- session：`session-de986dfc-1ff6-47b9-9df5-5b62b61dbbce`

## 取数与候选

- **首取数（09:56）**：候选 **57** 条（P1 25 / P2 32 / P0 0），弃选 18 条（在途 7 / 暂缓未触发复议点 11），`recommended_batch=3`（仅提示位，不截断），`parallel` = `undeclared`。
- **复核取数（10:42）**：同仓另一会话已于 09:59 锁定 `norm-gate-hygiene`（F-108 / F-173 / F-123 / F-26），候选降为 **53** 条（P1 21 / P2 32），弃选 **22** 条（在途 11 / 暂缓 11）；`parallel` = **`conflict_hint`**（16 条候选 × 在途批路径冲突）。
- M 册开放表为空，无里程碑阶段可派。
- **anomalies 5 条**（不阻断，见「实施发现」1）：F-06 / F-45 / F-95 / D-19 / F-151「承接的 worktree 不存在」。

## 重叠核查（本轮门的前提）

另一会话的锁定事实（提交与报告均已在 master / origin）：

| 编号 | change | 提交 |
|---|---|---|
| F-108 | `audit-migration-logic-in-norms` | `d02e0800` |
| F-173 | `align-fingerprint-scheme-replica-root` | `b7542165` |
| F-123 | `normalize-skill-version-anchor` | `659dcf75` |
| F-26 | `add-eol-policy` | `ccd7e613` |

- 迭代 `2026.11.29-norm-gate-hygiene`；树 `.agents/worktrees/norm-gate-hygiene`（基点 `ccd7e613`）；报告 `dev-notes/analysis/20261129-dispatch-norm-gate-hygiene/report.md`（提交 `1404d7a7`）。
- **直接重复 4 条**：首取数快照（09:56）早于该批提交 1–3 分钟，F-108 / F-173 / F-123 / F-26 仍以开放态出现在首轮候选；首轮 A 方案（F-108 + F-123 + F-146 + F-178 + F-169）随之作废。
- **机械冲突 16 条**：F-118、F-103、F-137、F-138、D-22、D-25、D-38、D-39、D-10、F-146、D-28、F-70、F-58、F-106、D-08、F-169（主因 F-123 把 `skills` / `.dsh/skills` 整树声明为触碰路径）。
- **同文件语义接触 9 条**（证据指针仍指四层迁移前旧路径，引擎漏判）：D-23、F-164、D-30、F-154、F-129、F-112、F-88、F-155、F-174。
- **本批 4 条判定 = 零机械冲突**：`parallel` 快照中无一条与 `norm-gate-hygiene` 冲突；唯一软接触 = F-108 声明「清点 norms 全文」，但 F-108 的 payload 触碰路径集不含 `norms/team/AGENTS-article.md`。

## 人确认（门）

- 首轮呈现（09:57）：候选 57 条 + 三个候选批（规范面卫生 / 治理线自洽 / 收口证据面）+ 自定义 + 全拒；用户选择「自定义」，指出与 `session-02c12092…` 已锁定批的重叠。
- 复核后二次呈现（10:42）：重叠三档 + 三组不重叠方案（文章与对外文档 4 条 / 收口证据与报告 3 条 / CLI 零接触 2 条）+ 等待收口 + 自定义。
- **用户选定**：F-121 + D-42 + D-40 + F-41，`feat_dir = converge-article-docs`，批次 = `2026.11.29`（今日默认）。

## 锁定（先锁定后建树）

| 编号 | 册 | change | 提交 | 并行判定 | 触碰路径集（payload 已留痕） |
|---|---|---|---|---|---|
| F-121 | F | `align-series-ref-notation-closed-set` | `9c6e6187` | parallel_ok | `norms/team/AGENTS-article.md` |
| D-42 | D | `unify-articles-product-shape` | `02ab57db` | parallel_ok | `norms/team/AGENTS-article.md` |
| D-40 | D | `add-article-code-ref-addressability` | `112e25ee` | parallel_ok | `norms/team/AGENTS-article.md` |
| F-41 | F | `align-docs-audit-residue` | `a8b86f7d` | parallel_ok | `docs/reference/objects.md` |

- 承接三段（四条同值）：`2026.11.29-converge-article-docs/converge-article-docs/feature/converge-article-docs`；去向列另附 `；落地计划（原拟立）：<原去向>`（承接段之外为散文，`parse_carrier` 按 `；` 截断，不参与三段判定）。
- 机械校验链：`dispatch-verify`（建树前，master 自检 + 条目命中）**ok** → 逐条 `append`（committer = ledger CLI，各自一笔提交，`status=appended` 四次）→ `precommit` **ok**（投影对拍 + 两册 checker 双绿；建树前又复核一次仍 ok）→ push `1404d7a7..29ce9fd0` → `origin/master...master=0 0`（锁定成功判据满足）。
- **并发写入**：锁定四笔提交（10:45:28–10:45:30）之后、push 之前，另一写者在同一 master worktree 登记了 `F-184`（提交 `29ce9fd0`，10:45:55）；push 将其一并发布。锁定判据按「origin/master = master」成立。

## 建树与迁入

- 建树：`git worktree add .agents/worktrees/converge-article-docs -b feature/converge-article-docs`，基点 `29ce9fd0`；`git worktree list` 见三棵（master + norm-gate-hygiene + 本批）。
- 终态复核（双入口）：`dispatch-verify --feat-dir converge-article-docs --item F-121 --item D-42 --item D-40 --item F-41 --ledger … --require-worktree` **ok**（`entry=master`）；以 `--root` 指向本树再跑 **ok**（`entry=worktree`，`branch=feature/converge-article-docs`、目录名、注册三项一致）。
- 迁入：会话工作目录切至 `D:\code\andops\.agents\worktrees\converge-article-docs`，`git rev-parse --show-toplevel` 与之一致。
- 终态 = **已派发并承接就绪**（锁定提交已推送 + 一棵 worktree 已建且注册 + 会话已迁入）。
- 交回：`/openspec-propose` 立本批 4 个 change，并在 `dev-notes/feature/2026.11.29-converge-article-docs/README.md` 页脚写 `**批次**：2026.11.29` + `**change 清单**：align-series-ref-notation-closed-set, unify-articles-product-shape, add-article-code-ref-addressability, align-docs-audit-residue`。

## 实施发现（留待登记，本 skill 不登记）

1. **在途 7 条无载体，5 条被引擎记 anomalies**。F-95（63/P1）、F-151（58/P1）、D-19（60/P1）承接的 `session-lifecycle-boundary` 迭代页仍在，但承载树已随 D-31 合并下线；F-06 / F-45 承接的 `closeout-report-conformance` 连迭代页都不存在。后果：三条 P1 高值项永久留在取数外。归口 = admit 归档阶段按承接反查关闭 / register 侧更新。
2. **F-41 余项现场已漂移**：① `docs/user-guide/windows-nginx-frontdoor.md` 已不存在，文件已迁 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md`（`docs/` 下 grep 0 命中）；② `docs/technical/` 已有 topic 子层（mode-system / assessment / report-renderer / shared-engine / norm-ownership），`docs/README.md:97-101` 即按子层引用；③ `docs/reference/objects.md` 仍五类无「数据」类。**change 立项时 [必须] 先复核收窄**，否则会按已消解的两条做空；本条不改台账（派发只锁对象）。
3. **F-121 / D-42 / D-40 同触 `norms/team/AGENTS-article.md`**：批内三 change 需顺序 apply，[禁止] 并行改同一文件；其内容边界（记法闭集 / 产物形态 / 引用可定位）本身也需要按顺序裁决，否则后两条会重复定义前一条。
4. **名称口径沿用兄弟批**：F-65（62/P1）去向为 `carry-closeout-threshold-tasks` 余项承接、未标「拟立」；F-155（38/P2）拟立名含中文（`align-host-doc-落点`）；两者已由兄弟批报告判为不可入批，本轮沿用，待 register / update 侧补合法拟立名。
5. **16 条机械冲突 + 9 条语义接触的根因同源**：台账证据指针仍指四层迁移前旧路径（如 `norms/AGENTS-docs.md` → `norms/core/AGENTS-docs.md`），`derived` 路径集失真，并行判定持续漏判。后续批次取数前应先把这些证据指针修正（与 F-108 / F-169 / F-178 家族同源），否则 `conflict_hint` 只能部分覆盖。
6. **台账推送并发**：F-184 登记与本批锁定交错，说明共享 master worktree 存在多写者窗口；本 skill 的 CAS / 幂等 / 投影对拍均通过，但「锁定成功判据 = push 后 origin/master = master」必须每次复验。

## 报告落点说明

派发报告无固定落点（D-38 待立项），暂按 analysis 面同构落本路径；D-38 立项后随裁决迁移。

**最后更新**：2026-11-29
**版本**：1.0.0
