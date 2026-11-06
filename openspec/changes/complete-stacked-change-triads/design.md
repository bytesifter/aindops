# Design

## Context

见 proposal.md「Why」。补充实现此方案所需的两个机制事实：

- **机械判据（`worktree_merge_check.py` `docs_triad`）按 change 名逐键独立读**：`dev-notes/{requirements,proposals,test-plans}/<change名>/README.md` 须存在且非空壳（≥1 个二级标题 + ≥1 个引用锚）；requirements 带 `R-<n>` 序号标识、test-plans 以 `R-<n>` 引用其覆盖的需求项、proposals 正文含 change 名。语义对齐（R → 决策 → needed 层的链覆盖）由门禁 AI 复核判定（`norms/AGENTS-docs.md` §1.8）。
- **表态段（`extract_declared_stances`）三态语义**：`needed` 激活对账；`not_needed` 为显式豁免、**reason [必须] 非空**（空 reason 视同 needed）；层缺失视同 needed（沉默从严）。

母本已具备按 change 切分的素材：迭代需求表每行带「关联 change」列（R-1→①、R-2→②、R-3→③、R-4→④），技术方案决策 D1~D6 各自服务单一 R 项。

## Goals / Non-Goals

**Goals:**

- ①③④⑤各有一套以 change 名为键的三方案 + 测试计划，`docs_triad` 逐键全 ok、表态段可解析——admit 拦截的事实基础（含⑤ 自身）消失。
- 单源约束：per-change 文件是迭代三方案的提取视图，不产生第二权威。

**Non-Goals:**

- 不改门禁机制（`docs_triad` / `extract_declared_stances` / 指纹排除清单均不动）。
- 不做堆叠模型立法（分支多 change 合法性、门禁键口径统一、per-change 问责强化——norms 另案）。
- 不动 master 同步、① 分支 ref / 工作树删除、重验证本身（归 qualify / admit / tidy 闭环）。

## Decisions

- **D1 per-change 三方案 = 迭代三方案的 scope 提取视图**：文件头标注「提取自迭代三方案 `dev-notes/<方案>/add-runner-go-image/`，迭代叙事仍权威」；正文只保留该 change 范围内的 R 项 / D 项与判据，引用母本路径 + 落地层契约（`openspec/changes/<change>/`）。[禁止] 引入母本之外的新需求或新决策——发现视图与母本漂移时改母本、再重提取。备选「独立成文重写」：两处权威必然漂移（§六.7），弃；备选「三 change 合用迭代键一套」：即现状，change 键判据仍缺，弃。
- **D2 表态分档**：①真实表态 unit=needed、systest=needed、e2e=not_needed（理由：①只改机器域供给选择表达面，行为宿主是目标机供给链，无 ns 消费面，e2e 演练不触及 `--only` 路径）；③④走 `norms/AGENTS-test.md` §3.1 文档 / 规范型等价捷径，三层 not_needed 各带非空理由（规范正文 / 用词变更，运行时行为零增量，由 unit 层 norms 检查器与旧名扫描在分支级静态守护；该守护不依赖③④各自的计划表态，不构成其计划义务）。备选「③④照抄母本 unit=needed」：会使 G3 对纯文档 change 产生证据对账义务，违背 §3.1 等价捷径的本意，弃。
- **D3 边界收口**：本 change 交付 = 9 个簿记文件 + 机械自检通过。master 锚修复、merge master、101 重验证、admit 重评、①分支删除全部留给既有闭环——在本分支顺手做任何一件都会构成新的堆叠，重演本次拦截。
- **D4 指纹后果接受**：补簿记必变树指纹，既有证据（`c5293a1`）作废；重验证与 master 同步、master 锚缺陷修复同批一轮完成（用户已认可顺序）。备选「把 dev-notes 簿记加入指纹排除清单」：改机制面超出本 change 权限，且稀释指纹问责；`AGENTS-test.md` §3.2 字面与 `FINGERPRINT_EXCLUDES` 的偏差（test-plans 未排除）一并归立法案核对。
- **D5 ⑤ 自身纳入 per-change 簿记（范围扩展）**：admit 第三轮（`dev-notes/governance/20261106-114132.md`）按 change 键将 ⑤ 自身列入未合并（三方案三缺 + 无表态段；计划缺失视同全层 needed、沉默从严）——per-change 键门禁对簿记 change 自身同样生效（递归）。追加 3 个文件（`dev-notes/{requirements,proposals,test-plans}/complete-stacked-change-triads/README.md`），体例取**独立迭代视图**：⑤ 无堆叠母本，上游指针指向本 change 的 proposal / design 全文（与 master 侧 `audit-qualify-admit-materials` 为①补簿记的体例同款）；表态三层 not_needed 各带非空理由（纯文档簿记，运行时行为零增量，由分支级检查器静态守护，不构成计划义务）。备选「照①③④提取视图体例」：⑤ 无母本可提取，硬造母本即制造双重权威（§六.7），弃。

## Risks / Trade-offs

- [视图与母本漂移] → D1 单源约束：per-change 文件头声明母本权威，门禁 AI 复核时对照母本比对。
- [③④ not_needed 后 G3 无证据钩子] → 文档 / 规范型变更无运行时行为；分支级 unit 层检查器照常运行（不依赖该表态），残余风险趋零。
- [簿记齐备 ≠ change 实质独立过门] → G3 证据仍为分支级共享；这是堆叠模型下的现状口径，per-change 问责的强化留给立法案。
- [指纹作废的重验证成本] → 已接受（D4），与两件必做事项同批，无额外轮次。

## Migration Plan

本 change 无运行时迁移面；落地顺序与闭环归属见 proposal.md「Impact」（master 锚修复 → 簿记 → merge master → 目标机重验证 → admit 重评）。回滚 = 删除本次新增的 12 个文件，无其他残留。
