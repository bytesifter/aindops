# dev-notes 迭代层说明

本页是 `dev-notes/` 的**静态说明页**：只讲命名与目录分类，不记录任何单次迭代的事实。

**本页不维护实时索引**：谁在做、做到哪、证据新旧，一律以现场为准——实时盘点归 `and-worktree-audit`（在途盘点）与 `and-env-tidy`（环境看管），本页[禁止]写「批次 × 状态」类表格或任何会随迭代漂移的清单。

## 一、一个迭代一个目录

一次迭代（worktree = 分支 = feature）对应一个目录：

```
dev-notes/<YYYY.MM.DD>-<feat_dir>/
```

- **`<YYYY.MM.DD>`**：受理日批次（**不是发布版本**）。版本只属发布域，不进迭代名；批次只能由人建目录时写入，入口与门禁[禁止]自行发明批次。
- **`<feat_dir>`**：由分支派生（剥 `feature/` 前缀、其余斜杠转连字符），是纯组织标签，且有损（`feature/a/b` 与 `feature/a-b` 会撞同名）。

## 二、身份权威是页脚，不是目录名

目录名只是投影，解析次序为「目录名后缀快路径 -> 读迭代 `README.md` 页脚确认」。页脚写法：

```
**分支**：<分支全 ref>
**批次**：<YYYY.MM.DD>
```

- `**分支**` 存全 ref（`feature/a/b` 与 `feature/a-b` 靠它才能分清），是迭代身份的唯一权威。
- 同名目录的页脚与当前分支不符（或页脚缺失）即判身份不可确认：入口非零退出，门禁阻断，[禁止] 静默复用。
- 写在迭代 `README.md` 里；目录名后缀与页脚不一致时，以页脚为准并修正目录名（或补齐页脚）。

## 三、目录分类

- **迭代目录**（`<YYYY.MM.DD>-<feat_dir>/`）：含三件套与迭代内测试证据，见下节。
- **非迭代产物**（与迭代目录同级，不属任何一次迭代）：
  - `governance/`：环境治理报告（规则见 `skills/and-env-tidy/references/governance-standards.md` 结构与判据章节）。
  - `analysis/`：分析报告（基调为「假设 -> 数据 -> 判决」，判决须含被证伪项与残留疑点）。
  - `host/`：主机治理运行证据。
  - `test-reports/`：**非迭代执行单元**（`master`、入口契约测试分支）的测试证据，走根布局 `<执行单元>/latest/...`。

## 四、迭代目录内容

```
dev-notes/<YYYY.MM.DD>-<feat_dir>/
├── README.md          迭代索引与身份锚（页脚 **分支** / **批次**）
├── requirements.md    迭代需求（含 R-<n> 序号标识）
├── design.md          迭代技术方案（区别于 docs/technical/ 全局技术方案）
├── test-plan.md       测试计划（含 test-stances 机器读表态段）
├── test-reports/      迭代测试证据（latest/ 当前面 + runs/ 历史留档）
└── changes/           按需拆篇视图（复杂需求 / 方案单一主题一篇）
```

- 三件套（`requirements.md` / `design.md` / `test-plan.md`）的**结构唯一权威**是 `skills/_shared/templates/dev-notes/` 下的三份模板；本页不复述小节清单。
- 齐备判据（存在 + 结构 ⊇ 模板骨架 + 每节去占位后非空 + 互引可检）与产出义务见 `norms/AGENTS-docs.md` §1.8；门禁证据寻址与双路径见 `norms/AGENTS-test.md` §3.2。

## 五、证据落点

- 迭代内：`dev-notes/<YYYY.MM.DD>-<feat_dir>/test-reports/latest/<层>/...`（入口按分支解析到迭代目录后落此）。
- 根布局（仅非迭代执行单元）：`dev-notes/test-reports/<执行单元>/latest/...`。
- 入口未命中迭代目录（分支尚无迭代目录）时回落根布局并报「缺迭代目录」，证据不丢；判定只认 `summary.json` 的 `code_fingerprint`，目录名只是组织标签。

## 六、存量边界

本页只管新布局。存量旧目录（`dev-notes/requirements|proposals|test-plans/<change>/` 等历史树）与归档 change 保持原貌，不在本页范围内，也不作为新迭代的落点样例。
