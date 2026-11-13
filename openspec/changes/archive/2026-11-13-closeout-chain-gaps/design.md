# Design：closeout-chain-gaps

## Context

现状事实（已核验，见 `proposal.md` 证据列）：

- 门禁在 `worktree_merge_check.py` 里以 `--dir` 的 `HEAD` 为评估尖：`wbc.changed_paths(dir, base)` 用 `base...HEAD` 与 `git status`；
- admit 的执行入口是 **master worktree**，因此它的 `HEAD` 是 master，`diff(master...HEAD)` 恒空；
- 收口两 skill 对内容类型无感知，只有「纯文档」一个特例（`**形态**：纯文档`）；
- `deploy/project.yaml` 两单位声明 `carrier: shared-runner`，但历史 unit 证据来自本地执行；
- 入口已有 `test --async` / `wait --job` / 长动作消费义务，skill 未使用；
- `AGENTS-skill.md` 无跨 skill 类型表；
- 远端 `origin/feature/*` 113 条，`admit` 只删本地。

## Goals / Non-Goals

**Goals**：七条缺口各给出可独立交付的修复单元；每单元都能被现有守卫与测试圈住。

**Non-Goals**：不重写收口链路的结构；不改变 deploy 入口的 runtime 语义；不一次性清理 113 条远端分支（先出台账，再按授权批量）。

## Decisions

### D1 门禁评估对象 = ref（修 #1）

```
judge(dir, ref="HEAD", base="master")
  发现迭代 / 携带：wbc.changed_paths(dir, base, ref)   ->  diff(base...ref) ∪ (ref==HEAD ? git status : ∅)
  证据指纹：code_fingerprint(dir, ref)                 ->  git 树指纹按 ref 取（不读工作区）
调用方：
  qualify：--ref HEAD
  admit  ：--ref feature/<迭代>   （dir 仍是 master worktree，只作查询句柄）
```

关键取舍：`git status` 只对 `ref==HEAD` 生效（工作区改动只属于当前检出）。**否决** "admit 也用 feature worktree 评估"：那个 worktree 在合并后会被回收，不可作为长期判定入口。

### D2 内容面路由（修 #2/#3）

```
迭代 README 页脚新增：**内容面**：code | article | norm | design | mixed
qualify / admit 读到后追加编排（AI 层，不改善机械门禁）：
  article -> and-article-validate（红线 + findings）
  norm    -> and-norm-audit（八维度判定板）
  design  -> and-design-audit
  mixed   -> 上述按命中面逐个调用
结论落验证报告 / 收口报告的「内容面审计」小节；审计失败按 skill 自身停止纪律处置。
```

`**内容面**` 与既有 `**形态**：纯文档` 的关系：`形态` 管**豁免**（三件套/测试），`内容面` 管**审计编排**，两者正交，可同时存在。

### D3 `carrier: local` 正名（修 #4）

- `test_units` 的 `carrier` 合法取值扩为 `local` / `in-image` / `shared-runner`；
- `local` 的语义：**由入口在「入口所在机器」（即目标机）本机派发执行**（`deploy.sh test --layer` 内部分派，不启容器），仍产出同构 `summary.json` 与指纹 → 单通道不变、证据口径统一；[禁止] 解读为「开发机跑测试」——开发机的 `pytest` 只是自检，不作证据；
- 判据：[推荐] 仅环境无关层（纯函数 / 脚本 / 静态检查）用 `local`；环境相关（systest / e2e）[必须] `shared-runner` 或 `in-image`；
- `verification-pipeline.md:29`「[禁止] skill 自跑」不变——禁的是**绕过入口**，不是禁本地机器。

### D4 异步接线（修 #5）

两个收口 skill 的长动作（`build` / `up` / `warm` / 长 `test`）一律：`--async` 取句柄 → `wait --job` 轮询 → 报告转述 stage / 存活 / 耗时；同步形态仅用于秒级动作。**否决** "skill 自己起后台进程"（入口已提供句柄与 collector，另起进程会绕开入口）。

### D5 skill 类型表（修 #6）

| 类型 | 定义 | 允许 | 禁止 |
|---|---|---|---|
| 流程类 | 有终态判定 + 门禁 + 停止纪律 + 推进顺序，改变对象状态 | 编排能力调用、门禁判定、状态推进、留痕 | 实现能力细节（构建 / 部署 / 测试执行 / 审计规则） |
| 能力类 | 单一输入 → 单一输出，幂等可重入 | 被任意流程调用；只读或受控写自身产物 | 放行判定、写主干、推进状态 |
| 入口层 | 能力的另一种载体（`deploy.sh` 动词） | 被流程以动词调用 | 被 skill 直接绕过 |

判据一句话：**"会不会改变对象状态 + 有没有门禁"** → 有则流程类；**"输入输出是否单一"** → 是则能力类。

按此表，`and-env-tidy`（盘点 + 处置）应拆为「盘点（能力）」与「处置（流程）」；`and-machine-manage` 的三模式需在 skill 内标为子能力。

### D6 分支台账与回收（修 #7）

```
能力：分支台账（只读；并入 and-worktree-audit 的「分支」节，或独立 and-branch-reclaim）
  输入：origin/feature/* + 本地 feature/* + worktree 列表 + 会话/change 关联
  输出：每条 = 分支名 / 尖端 SHA / 分类 / 理由
    A 已并入 master        -> 可删（本地 + 远端）
    B 未合并 + 有现场       -> 保留（worktree 或活跃会话）
    C 孤儿（三者皆无）      -> 交 and-feature-discard 人挑
流程：
  admit   合并后 [必须] 删本次远端分支（push --delete），SHA 入收口报告
  discard 候选 = 台账 C 类（不再从现场报告反推）
```

台账**必须**记录每条分支尖端 SHA 后才允许删除（远端删除不可回滚）。**否决** "由 env-tidy 顺手批量删远端"：env-tidy 的职责是本地残留与派生残留，远端分支删除属不可逆动作，须走 discard 的授权通道。

## Risks / Trade-offs

- [D1 同时改两处判定] → 迭代发现与指纹必须成套改并成套测；迁移期允许 `--ref` 缺省 HEAD 保持旧行为。
- [D2 编排失败被静默] → 审计结论必须写入报告与 `notes`，不允许"调了但没记"。
- [D3 被滥用] → 仅声明面显式声明 + 入口派发；守卫可加"环境相关层不得声明 local"的检查。
- [D6 误删远端] → SHA 留痕 + 逐条授权 + 台账先于删除；批量前先在 A 类小样本上验证。
- [113 条存量] → 分两批：先 A 类（可机判），C 类留人挑；不追求一次清空。

## Migration Plan

1. D1（`--ref`）+ 测试 → 让准入不再必挂；
2. D6 台账（只读）→ 先出 113 条的分类报告，再按授权回收；
3. D4 异步接线（纯 skill 改动）；
4. D2/D3 规范 + 入口改动（`**内容面**`、`carrier: local`）；
5. D5 类型表（体系性改动，放最后，避免前面四项被归类的争论拖住）。

## Open Questions

- 分支台账落 `and-worktree-audit` 还是新立 `and-branch-reclaim`？取决于 D5 类型表定型（台账是纯能力，audit 也是能力，合并更省 skill 数）。
- `**内容面**` 是否需要机械校验（如 `mixed` 必须列出子面），还是纯 AI 编排声明？
