# 迭代需求：open-ledger-sweep

- 分支：feature/open-ledger-sweep
- 批次：2026.12.13

## 需求清单

- R-1 钉死文档页脚「最后更新」语义：根 `AGENTS.md` §六.2「元数据标准」条目增判据句（「最后更新」= 最后实质修订：内容行变更之日；纯格式 / 锚点 / 链接修正 / 元数据自身更新不算实质修订），`norms/core/AGENTS-docs.md` §1.4 随行同源对齐，两文件页脚 bump（对应 change `pin-doc-footer-semantics`）
- R-2 刷新 docs 页脚时效：27 篇「最后更新」改最后实质修订日（29 候选中 7 篇核实免改），「版本」行按 §1.4 同刷复核（34 篇现值 1.3.0 与映射目标一致零改动）（对应 change `refresh-doc-footer-freshness`）
- R-3 §3.9 跨篇引用记法正交矩阵（`§N` 与「第 N 节」等价、与篇号 / 篇名寻址自由组合，四格全合法）+ 简称派生规则（标题冒号前部分、全篇统一、视为可寻址，派生为主登记为辅）+ 五处随行核对（对应 change `clarify-article-ref-notation`，承载 F-207 + F-208）
- R-4 项目层暂落点条款：未建 norms/project/ 时新增项目级约定带「待迁入 norms/project/」标注暂落（项目根 AGENTS.md 标注段或规划文档），机械语义三处贯通（契约 §三 暂落点条款 + §四 基址树「待迁入」态、根 AGENTS.md §2.2/§四 加载条件、aind-project-audit norm-face N1 降级判定）（对应 change `declare-project-tier-fallback`）
- R-5 台账决策反转可追溯：契约双通道条款（close/reject「关联台账」显式键 + update 终态注记通道）+ 引擎三处（validate_event 空依据 finding 与关联键校验 / replay close-reject 显式关联追加 / update 作用于已关闭行）+ D-06 / D-20 存量注记入库（对应 change `ledger-reversal-linkage`）
- R-6 C6 免核判据拓扑化：合并第二父 ∈ HEAD 主干一阶父链（词面降级兜底），46 条候选逐条复核（改后 41 条：闭环 34 / 人工核 7，差集恰为词面漏检 5 条 +0）（对应 change `audit-tag-closeout-candidates`）
- R-7 `audit.tree_view.whitelist` 段补种（cli/templates、_shared/templates、declaration-contract 三类 pattern）+ exclude 补 `cli/node_modules/`：孤立候选 29→0，审计 C4/C7 解锁（对应 change `seed-tree-view-whitelist`）
- R-8 变更-文档映射表（AGENTS-docs-flow §二）增「skill 新增/退役/重命名」行 + 三条配套说明句（mode 投影唯一权威 / 纯内部豁免既有通道 / retired-names 硬义务）（对应 change `add-skill-lifecycle-doc-mapping`）
- R-9 `aind update` 固化组合档：升级前 `chore(aindops): pre-update <源SHA>` 固化现场 + 升级后 `chore(aindops): update <CLI版本>` 固化产物、固化范围全部未提交内容、非 master 检出只警告不提交、默认不 push 显式 `--push`（受非主干闸门）、checkTargetDirty 检查面扩齐（对应 change `add-update-solidify-option`）

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 台账 F-205 拆件之件2：语义未钉死导致页脚时效漂移随内容变更持续累积；姊妹件1 的刷页脚判据依赖本件产出，先立先合并 |
| R-2 | P2 | F-205 件1：按页脚判断文档新旧得出错误结论、check_docs 不覆盖时效面，29 篇漂移持续累积 |
| R-3 | P2 | F-207 + F-208：21 处引用每轮吃建议级 finding、简称两难无出口，每篇成文复发 |
| R-4 | P2 | F-209：项目层偏离约定无处合法落笔或被判错层，审计 / 校验每轮需人工解释 |
| R-5 | P1 | F-206：权威源台账自相矛盾无解决指针，同类反转每次复发重复丢失（C2/C9 双解锁） |
| R-6 | P2 | F-211：历史对账债长期挂账，审计与发布两线都无法按指认复核 |
| R-7 | P2 | F-212：声明指向的取值段缺位（P3 断层），豁免机制空转、候选面每轮重复产出 |
| R-8 | P2 | D-53：skill 增删类迭代文档同步靠人工列项、映射兜底为零，投影漂移靠下轮审计发现 |
| R-9 | P1 | D-52：升级 diff 不可审计、dirty 尾巴永不收敛，每次 update --all 后人工逐项补提交 |

## 判据摘要

- R-1：根 `AGENTS.md` §六.2 插入判据句与 change design D2 逐字一致；`AGENTS-docs.md` §1.4 追加 D3 同源对齐句；两文件页脚 bump；`check_norms` rc=0；norm-map 零改动；C1 判据读法复核成立
- R-2：34 篇复核表逐行「新页脚 = 最后实质修订日」差值归零；`check_docs` rc=0；机械面复跑 29→6 残差全归因（形态 b 后置排除类）
- R-3：`check_norms` rc=0；L2 探针基线 3 条目标 finding → 改后 0；缓存 key 变更（规范文本抽取自动失效）实锤；四格矩阵与 design D1 逐格一致
- R-4：`check_norms` / `check_docs` rc=0；N1 样例双判定（标注形态 → 提示不判错层；无标注 → 照判不合规）；check_core_snapshot / check_skill_copy_sync rc=0
- R-5：pytest 全量 969 绿（新增 8 用例）；存量流重放投影逐字节不变（SHA256 前后一致）；D-06 / D-20 注记在位各 1 处；两本台账 checker rc=0
- R-6：pytest 37 绿（16 新用例）；对拍 46→41 差集恰为词面漏检 5 条同步形态、新增 0；复核报告 46 条逐条结论态零悬空；`check_norms` rc=0
- R-7：tree_view 实跑孤立候选 29→0；whitelisted 25 条三类抽检吻合；yaml 解析 + load 判据 rc=0；C4/C7 注记就位
- R-8：`check_norms` rc=0；映射表 13 行 3 列结构一致；行文形态核对 4 项全过（引号词列表 / 单行多目标 / retired-names 措辞 / 豁免口径）
- R-9：CLI node --test 150/150（新增 solidify 19 用例）；master 双 commit / 无现场单 commit / 非 master 跳过 / `--no-solidify` / `--push` 档 / 非 master 不推 / `--all` 批量 / 串联清单全场景绿；真实登记表 dry-run 冒烟零写入

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 台账（master 侧） | 9 个 change 关闭注记 + tag-closeout 7 条人工核清单处置（闭环 3 / 补承接行 1 / 豁免注记 1 / 复核 2） | 否 | aind-feature-admit 归档阶段按承接反查归口 |
| 台账（候选登记） | footer_freshness.py 机械口径对齐「实质修订」语义、C4 行内引用建边精度（(c) 类） | 否 | 候选补登记（aind-workitem-register，人触发） |
| 发布环（远期） | D-52 固化机制事实供 M-03 发布环 deploy 动作消费 | 否 | M-03 立项时 |
