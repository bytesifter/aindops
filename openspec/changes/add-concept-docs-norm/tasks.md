# Tasks：add-concept-docs-norm

> 本 change 为纯规范变更（无代码实现任务，AGENTS-openspec.md §二 测试下限不适用，无需豁免声明）。验证锚点：`python skills/_shared/tests/check_norms.py` 全量、`openspec validate`、`and-norm-audit` 重跑。与并行 change `add-prose-style-norm` 的合并顺序：两者对 `norms/agents-defaults.yaml` 的编辑在不同顶层段（本 change 动 `layout.docs`，彼 change 动 `prose:`），合入序互不阻塞，但两 change 均合入后须复核两段齐全（任务 4.1）。

## 1. 概念文档类型身体（norms/AGENTS-docs.md §1.2/§1.3）

- [x] 1.1 在 §1.3 补「概念文档」条目四项（是什么/何时写/写什么/怎么写）：落点 `docs/concepts/<主题>/`（README + 按需拆篇，对齐 §1.7 模式）、骨架「对象 → 模型 → 场景 → 边界」且禁止调查过程叙述；并补声明式双端条款——声明行格式契约（单行、头部固定、含固定 token「真值锚：不朽端 / 真值锚：精确端」，token 字面在实施时按 grep 实测定稿）、端别判据（删台账具体值看结论）。验证：写一段示例文档头部，`Select-String "真值锚"` 能命中且端别唯一 ✓（sample 命中 1 行端别唯一；token 字面定稿为「真值锚：不朽端 / 真值锚：精确端」）
- [x] 1.2 在同一 §1.3 条目内补不朽端纪律（禁状态断言入正文、证据入台账带 as-of 戳、台账允许烂、正文结论不得依赖台账现值、零同步义务）、不朽端质量线四项（结论可复算/一名一概念/边界完备/无裸状态断言）、三试金石仅作识别器条款、精确端纪律（版本戳 + 同步义务 + 衰减率条款：符号 > 行号 > 取值）、出处闸门三类归属本地完整表述（不跨层引用 AGENTS-article.md）。验证：新条目模态标记全为 [必须]/[禁止]/[推荐]（无 SHALL/MUST），`check_norms.py` 通过 ✓（SHALL/MUST=0；check_norms 全量 0 errors）
- [x] 1.3 在 §2.3 文档目录表补 `docs/concepts/` 行；在 §三 变更-文档映射补「精确端概念文档」同步触发行（上游变更影响其正文事实时随改；不朽端零义务）。验证：两处 grep 各命中一行，映射行格式与表内既有行一致 ✓（另补 §1.2 按有无清单与 §1.8 层2 枚举的 concepts 登记，保持目录描述单一口径）

## 2. 默认值登记（norms/agents-defaults.yaml）

- [x] 2.1 `layout.docs` 段补 `concepts:` 行（`docs/concepts/<主题>/`）；`user-guide` 注释让出「核心概念」表述（改为指向 concepts 落点）。验证：YAML 可解析（`python -c "import yaml;yaml.safe_load(open('norms/agents-defaults.yaml',encoding='utf-8'))"`）且守卫 `check_no_loose_defaults.py` 通过 ✓（yaml ok；散落常量 0 处命中）

## 3. 细化链豁免（norms/AGENTS-project.md §6.3）

- [x] 3.1 §6.3 细化链处补一句：概念文档不在细化链上、不产约束。验证：grep 命中，且不与 §6.3 既有链节点表述冲突（`check_norms.py` 通过）✓（L242 命中；check_norms 0 errors）

## 4. 默认值与并行 change 合并复核

- [x] 4.1 若 `add-prose-style-norm` 已合入：复核 `agents-defaults.yaml` 同时含 `layout.docs` concepts 行与 `prose:` 段，两段互不覆盖；若未合入：跳过并在任务旁注记「待彼 change 合入后复核」。验证：YAML 解析通过、两段内容与各自 proposal 一致 ✓（〔注记·待彼 change 合入后复核〕`add-prose-style-norm` 尚未合入 master，本任务按条件分支跳过复核；YAML 解析已通过，`layout.docs` concepts 行在位。彼 change 自身 tasks 含对应复核任务 4.2）

## 5. 案例附录（norms/AGENTS-docs.md 概念文档条目末）

- [x] 5.1 补案例章节：A《一条请求为什么必须回到同一台机器》/ B《状态为什么可以被留下》的端别判定过程（litmus 演示）与 B 篇两行无锚引用实违描述；实违清偿记为 mynewapi 侧对齐债，本仓不清偿。验证：案例引用的两篇文档路径与实违行号与提案记录一致 ✓（提案已补记 L24/L26；案例引用路径 docs/stateful-inference/{request-journey,state-ownership}.md 与行号一致）

## 6. 全量校验与审计回归

- [x] 6.1 运行 `python skills/_shared/tests/check_norms.py` 全量通过；`openspec validate --change add-concept-docs-norm` 通过。验证：两条命令退出码均为 0 ✓（check_norms 0 errors / 0 warnings；validate valid + skip_specs INFO）
- [x] 6.2 重跑 `and-norm-audit`，重点核对 ④边界与重复（概念文档条目与 article.md 结构禁令的分工表述）、②交叉引用（新增指针可达）、⑦模态标记。验证：审计报告无新增违规项 ✓（八维度 7 通过 + 1 待确认〔③ 闸门双源，design D6 明示取舍，待人工裁决〕；确证问题 0；check_skill_contracts 四面 0 命中）
