# dev-notes 动作分类学说明

本页是 `dev-notes/` 的**静态说明页**：只讲顶层动作分类、命名与落点，不记录任何单次动作的事实。布局的规范权威是 `norms/AGENTS-docs.md` §1.8（顶层动作分类学：**每类动作一个目录，每次动作一个子目录，实例[禁止]平铺顶层**）；本页是总账视图，[禁止]复述其判据正文。

**本页不维护实时索引**：谁在做、做到哪、证据新旧，一律以现场为准——实时盘点归 `and-worktree-audit`（在途盘点）与 `and-env-tidy`（环境看管），本页[禁止]写「批次 × 状态」类表格或任何会随迭代漂移的清单。

## 一、动作分类学总账

| 动作类 | 目录 | 实例粒度（一次动作一个子目录） | 唯一生产者 |
|--------|------|--------------------------------|-----------|
| 迭代（开发收口） | `feature/` | `<YYYY.MM.DD>-<feat_dir>/`（活迭代）；`<merge日期>-<feat_dir>/`（历史迭代，考古收敛产物） | 人建目录；`and-feature-qualify` / `and-feature-admit` 消费 |
| 分析 | `analysis/` | `<YYYYMMDD>-<主题>/report.md` | `and-worktree-audit` + 人工 |
| 治理 | `governance/` | `<YYYYmmdd-HHMMSS>/report.md`（master 集成验证证据落同目录 `evidence/`） | `and-env-tidy` / `and-feature-admit` / `and-feature-discard`（三类混居，靠报告头部标识区分） |
| 主机治理 | `host/` | `<hostname>/`（内部：`runs/` 运行记录 + `<主题>.md` 文档 + 台账副产物） | `and-localenv-govern` |

**常驻页 / 常驻面（非动作类）**：`issues.md`（单文件问题台账）与 `backlog.md`（单文件需求台账：开放表 + 已交付 / 已拒绝索引）均为单文件常驻页——schema / 生命周期见各自文件，位置与类型规则见 `../norms/AGENTS-docs.md` §1.8；`ledger/`（台账事件流事实面，按月 JSONL 分片，两本台账 md 为其只读投影）与 `raw/`（证据原件外置 + `manifest` 指针面）为常驻目录面；它们不是「一次动作一个子目录」的动作实例。

## 二、迭代动作（`feature/`）

一次迭代对应一个目录（迭代与 worktree / 分支**无绑定**、多对多：一个迭代可分多个 worktree 做，一个 worktree 也可先后承载多个迭代）：

```
dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/
```

- **`<YYYY.MM.DD>`**：受理日批次（**不是发布版本**）。版本只属发布域，不进迭代名；批次只能由人建目录时写入，入口与门禁[禁止]自行发明批次。
- **`<feat_dir>`**：由分支派生（剥 `feature/` 前缀、其余斜杠转连字符），是纯组织标签，且有损（`feature/a/b` 与 `feature/a-b` 会撞同名）。

### 身份权威是页脚声明，不是目录名，也不是分支

目录名只是投影，解析次序为「目录名后缀快路径 -> 读迭代 `README.md` 页脚确认」。页脚写法：

```
**批次**：<YYYY.MM.DD>
**change 清单**：<逗号分隔的 change 名>
**形态**：纯文档        ← 可选；仅纯文档迭代声明
**内容面**：code | article | norm | design | mixed   ← 可选；收口时强制调用对应审计 skill
```

- 迭代身份由**声明**确定，与 worktree / 分支**无绑定**：页脚 [必须] 含 `**批次**` + `**change 清单**` 两行；`**分支**：<全 ref>` 已删除，不再作为身份锚或判定依据——存量迭代的旧 `**分支**` 行**读入忽略、不回改**（判据唯一权威 `norms/core/AGENTS-docs.md` §1.8「迭代身份权威（声明制）」）。
- 多个候选目录的页脚都无 `**分支**` 行时，入口按目录名唯一命中放行；需显式指认迭代目录时用入口 `test --iteration <目录名>`（判据见 `norms/flow/AGENTS-deploy.md` §一）。
- 页脚声明了与当前分支不符的 `**分支**` 行即判身份冲突：入口非零退出，门禁阻断，[禁止] 静默复用同名迭代目录。
- `**形态**：纯文档` 是**纯文档迭代豁免**的声明（判据唯一权威 `norms/core/AGENTS-docs.md` §1.8「纯文档迭代豁免」）：声明后由门禁机械复核本轮 diff ⊆ 白名单（`docs/` `articles/` `dev-notes/`），未声明从严、复核未通过豁免撤销；[禁止] 把 norms/ 或 skills/ 改动计入纯文档迭代。

### 迭代目录内容

```
dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/
├── README.md          迭代索引与身份锚（页脚 **批次** / **change 清单** / 可选 **形态** / **内容面**）
├── requirements.md    迭代需求（含 R-<n> 序号标识）
├── design.md          迭代技术方案（区别于 docs/technical/ 全局技术方案）
├── test-plan.md       测试计划（含 test-stances 机器读表态段）
├── test-reports/      迭代测试证据（latest/ 当前面 + runs/ 历史留档）
└── changes/           按需拆篇视图（复杂需求 / 方案单一主题一篇）
```

- 三件套（`requirements.md` / `design.md` / `test-plan.md`）的**结构唯一权威**是 `skills/_shared/templates/dev-notes/` 下的三份模板；本页不复述小节清单。
- 齐备判据（存在 + 结构 ⊇ 模板骨架 + 每节去占位后非空 + 互引可检）与产出义务见 `norms/AGENTS-docs.md` §1.8；门禁证据寻址见 `norms/AGENTS-test.md` §3.2。

## 三、证据落点

- 迭代内：`dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/test-reports/latest/<层>/...`（入口按分支解析到迭代目录后落此）。
- master 集成验证证据：`dev-notes/governance/<YYYYmmdd-HHMMSS>/evidence/<层>/...`（随 admit 档案袋平铺，权威见 `norms/AGENTS-test.md` §3.2）。
- 非迭代执行单元（契约沙箱 / 违规直跑 / 散装手动验证）：证据落显式 `EV_ROOT` 指定的临时面，不入库、不常驻、轮次即弃；[禁止] 向 `dev-notes/` 持久落证据（回落收容已退役，见 `norms/AGENTS-test.md` §3.2）。
- 入口未命中迭代目录（分支尚无迭代目录）时默认**拒跑**并报「缺迭代目录」（两条合法路径：建迭代目录 / 显式 `EV_ROOT` 沙箱）；判定只认 `summary.json` 的 `code_fingerprint`，目录名只是组织标签。
- 治理与分析报告是**报告**不是测试证据：落各自动作子目录的 `report.md`（§一 实例粒度列），[禁止] 混入 `test-reports/`。

## 四、无主文档处置

`dev-notes/` 不设常设收容目录。冒出的文档若对不上任何 change 与迭代（手写分析稿、无名工具报告等）：

- **优先考古归位**：先用归组方法（提交考古 / 名字匹配 openspec 归档）还原其所属迭代，归入 `feature/<merge日期>-<feat_dir>/`。
- **真无主开 change 定去处**：考古无解时开 change 决定落点（归 `analysis/`、入 `docs/` 或删除），[禁止] 塞进任何现有动作目录蒙混。

（历史迭代的形态与「考古还原，非当期产物」身份锚见 `norms/AGENTS-docs.md` §1.8「历史迭代目录」。）
