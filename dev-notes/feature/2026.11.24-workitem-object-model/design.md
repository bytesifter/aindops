# 迭代技术方案：workitem-object-model

- 分支：feature/workitem-object-model
- 批次：2026.11.24

## 背景与约束

- 台账事实面 = `dev-notes/ledger/events/` 的 append-only JSONL 事件流；各本 md 是 `ledger.py render` 产出的只读投影，checker 以「投影 ≡ render(events)」对拍守卫。
- 台账写动作只能在 master worktree 执行（`AGENTS-docs.md` §1.8 单写者）；本迭代作为 feature worktree 只产出清单与交接记录，不执行 `append`。
- 引擎现状：册闭集与文件映射写死在 `ledger.py`，册元组 `("F","D")` 在 7 处各写一份——这既是逐册扩展的摩擦源，也是「两侧口径不一致」类缺陷反复出现的结构性原因。
- 旧名约束：`roadmap` 已在 `norms/retired-names.yaml` 退役（→ `charter`），契约守卫对活跃面全量拦截；因此 M 册文件与 checker 必须避开该词根。
- 仓内约束：`openspec/` 不设 specs（`AGENTS.md` §六.9），四条 change 均 `skip_specs: true`；测试义务 = 2 unit + 1 systest + 1 e2e（`deploy/project.yaml`）。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|---|---|---|---|
| D1 | 引擎引入 `LEDGER_SPECS` 册注册表，其余消费面按册集合遍历 | 7 处散落元组是逐册扩展摩擦点，且易产生口径漂移（F-115 类） | 保留元组逐处加 `"M"`：下批加 T 再来一遍，否决 |
| D2 | 新增里程碑与任务两本常驻台账，而非在 `backlog.md` 增「类型」列 | 评分列与派发语义只属于 F/D/M；T 无评分，混表会让 checker 出现条件分支 | 单表多类型：判型与派发语义纠缠，否决（用户裁定新册） |
| D3 | 父子关系单侧表达（M 行「子项」列），子册不设「父」列 | 双向列会同时破坏 F/D 两册 schema 与 checker，收益仅子行可读父 | 双向「父 / 子」列：破坏面大，否决 |
| D4 | 重定类型走新增 `retype` 事件（append-only，编号保留、前缀改） | `close + register` 会把一条事项劈成两行、断掉 lineage 与评分连续性 | 软映射别名列：查询与派发要处理两套编号，否决 |
| D5 | T 册不参与定级与派发（无评分列，`dispatch-plan` 排除） | 探讨类事项一旦可派发即重演「塞进 D」的判型失真 | 给 T 评分并纳入派发：语义错位，否决 |
| D6 | 并行判据用声明式触碰路径集 + 冲突提示，判定不阻断 | 派发时 change 尚未生成，必须有声明位（`## 触碰路径`）+ 回退派生；硬门会诱发绕行（F-132 教训） | 引擎 diff 推导：派发前无内容，不可行；硬阻断：诱发绕行，否决 |
| D7 | 派生路径只认文件形态，排除 `dev-notes/` 与 `openspec/changes/` | 台账由 master 单写者提交、工作台自身按 change 目录隔离；裸目录与任何文件必然前缀相同，只会制造噪音 | 全量路径参与：首版实测假冲突 51 条，否决 |
| D8 | 已合并 / 历史承接批次不算「活批次」 | 树不在现场或 `承接: 历史…` 的批次不构成并行约束，否则判定永远冲突 | 全部计入：实测出现 `?` 批次与已合并批次，否决 |
| D9 | openspec 侧改规范（批次例外），不改派发标准为 per-change 建树 | 「迭代 / 分支与 change 无绑定」已是规范事实，批次树是该事实的直接实现；改派发会推翻一棵树 N change 的成本模型 | per-change 建树：N 树 N 会话，与批次契约整体重写，否决 |
| D10 | M/T 重定事件移交 master 侧执行，本树只出清单与交接 | 单写者红线（§1.8）不可破；交接待办写入迭代 README 与 change tasks，触发点可复核 | 本树破例 append：违反单写者，否决 |

## 关键取舍

- **两本新册 vs 单表扩展**：选了新册，付出「§1.8 白名单扩到四处 + 下游项目需播种空册」的代价；换来评分 / 派发语义干净。
- **`retype` 事件 vs 关闭重建**：选了事件，付出「replay 要处理双册生效 + append 要查目标册重号」的复杂度；换来单行履历与 lineage 连续。
- **并行判定只提示**：选保守提示，付出「冲突需人来裁」的代价；换来派发流程不被硬门卡住。
- **全量甄别但重定移交**：清单在本树产出（可复核），执行留 master 侧（合规），代价是收口前需一次跨会话交接。
- **推荐退让**：`roadmap` 词根因退役名约束改为 `milestone`，代价是与台账行原措辞（「里程表 / roadmap」）不一致，需在 design 记因。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 所有经 `and init/update` 安装本体系的下游项目 | 新增 `dev-notes/milestones.md` 与 `dev-notes/tasks.md` 两本台账（或让 checker 对缺册「跳过并记因」）；`§1.8` 白名单与 `layout.dev_notes` 随分发更新 | 是（缺册时 `precommit` rc=2 直接红） | 待立（建议 `seed-ledger-pages-on-update`） |
