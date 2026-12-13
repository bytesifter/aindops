# seed-tree-view-whitelist 实施与验证证据（apply 阶段）

> 迭代：2026.12.13-open-ledger-sweep · change：seed-tree-view-whitelist（台账 F-212）
> 执行日期：2026-12-13 · 执行入口：`D:\code\andops\.agents\worktrees\open-ledger-sweep`
> 涉改面：`norms/agents-defaults.yaml`（audit.tree_view 段 whitelist 三类 pattern + exclude 补项）+ `norms/core/AGENTS-audit.md`（C4 / C7 注记 + 元数据随行）· 引擎零改动（`skills/**` / `cli/**` 无触碰）

## 0. 改动前基线探查（防静默空表的前置实证）

对 `skills/aind-project-audit/scripts/tree_view.py` 解析形态做改动前实证：

- 改动前 `load_config` 实测：`whitelist_patterns=[]`、`exclude` / `scan_scope` 均为内置默认四 / 七项（yaml 列表项从未被解析，运行时一直走 `DEFAULT_CONFIG`，数值恰好一致故无感知）。
- 既有键行正则实测：`    exclude:                     # 扫描排除面…` 与 `    scan_scope:                  # …` 带**行内注释**的键行均不匹配键行正则 `^\s*([\w_]+):\s*$`（判 False）——即键行有行内注释时，该段 yaml 列表项在引擎侧**整体不可见**。
- 计划 whitelist 格式（bare 键行 + 6 空格 `pattern: "…"` 行）经 `:98-100` 专用正则 `(?ms)^    whitelist:\s*$(.*?)(?=^    \S|\Z)` 模拟验证：命中且恰提取 3 条。

## 1. 逐任务验证记录

| 任务 | 状态 | 验证命令（等价形态，见注记） | rc | 结果 |
|---|---|---|---|---|
| 1.1 补种 whitelist 段 | ✓ | `python <tmp>\chk_seed_tvw.py`（判据 A 等价 `python -c "import yaml,io;yaml.safe_load(io.open('norms/agents-defaults.yaml',encoding='utf-8'))"`；判据 B 等价 `python -c "…load_config(Path('.'))[0]['whitelist_patterns']…"`） | 0 | `YAML_OK`；`SOURCE defaults`；`WL_COUNT 3`，三条恰为 `cli/templates/**` / `skills/_shared/templates/**` / `skills/_shared/references/declaration-contract.md` |
| 1.2 exclude 补 `cli/node_modules/` | ✓ | `python <tmp>\chk_seed_tvw_ex.py`（yaml 解析 + `load_config` exclude + `enumerate_nodes` 节点集核对） | 0 | `YAML_OK`；exclude 含 `cli/node_modules/`（实载 9 项 = 内置默认 4 + yaml 4 重复 + 补项，重复无害，见偏差①）；节点集 `NODE_MODULES_IN_NODES 0`（7 件不再入集） |
| 2.1 C7 / C4 注记 | ✓ | `python skills/_shared/tests/check_norms.py . --format text` | 0 | errors=0 / warnings=12（全部为存量 norm-ref-direction advisory，与 master 基线同数，零新增；涉改两文件零命中）。C7 :111 `就绪（白名单已就位，2026-12-13）；沉淀归宿=N3 机械层`；C4 :109 `就绪（白名单豁免已就位，2026-12-13 实跑孤立候选归零）`；`:40` 声明句与 §2.1 判据正文未动；元数据随行 `最后更新 2026-12-13 / 版本 1.3` |
| 3.1 实跑孤立扫描 | ✓ | `python skills/aind-project-audit/scripts/tree_view.py --root . --format text`（两轮：run1 注记前 / 终轮注记后，均落盘） | 0 | `孤立候选（C4）：0 条（占位豁免另 26 条）`——29 → 0；节点 189 / 边 1421，两轮结果一致（注记行无路径引用，扫描面零扰动） |
| 3.1 whitelisted 抽检 | ✓ | `python <tmp>\chk_seed_tvw_wl.py`（`collect()` 全量后按 `orphans[*].whitelisted` 抽检，防静默空表） | 0 | `FINDING 0`；`WHITELISTED 25` 恰三类：cli/templates 10（该子树 11 节点，`command.md` 已有入边故非孤立）+ `_shared/templates` 14 + `declaration-contract.md` 1；`NODE_MODULES_NODES 0`；占位豁免 1（`skills/_shared/references/ledger-contract.md`，既有） |
| 3.2 check_norms 回归 | ✓ | `python skills/_shared/tests/check_norms.py . --format text` | 0 | 同 2.1 行；完整输出已落盘 `seed-tree-view-whitelist-check-norms.txt` |

> 执行面注记：本执行入口（DSH pwsh 工具层）会剥离命令内嵌引号，`python -c "…"` 单行形态不可用；各判据改以等价临时脚本执行（脚本内容即判据原文的逐条翻译），rc 与输出如实记录。临时脚本在系统临时目录，不入仓。

## 2. 偏差与记因

- **偏差①（design D3 字面形态不可运行，按 D3 自身仲裁规则执行）**：D3 的 yaml 示例块保留 `exclude:` 键行内注释并追加 `- "cli/node_modules/"`；实证表明键行带行内注释时通用解析器不识别该键（键行正则 `^\s*([\w_]+):\s*$` 判 False），补项会静默不可见、7 件 node_modules 候选必残留，任务 1.2 / 3.1 判据必挂。按 D3 明文「tasks 验证判据以实跑归零为准，不以书写形态为准」，将键行改为 bare `exclude:`，原注释内容一字不改移为键行上方独立行，并在键行上方补一句防回归注释（`agents-defaults.yaml:552-554`）。此为达成裁决案1运行时目标的唯一零引擎改动路径。
- **记因②（建议 design 触修，不阻塞）**：design D2 的 yaml 示例块在 `whitelist:` 键行后带行内注释，与其自身援引的解析正则锚定 `^    whitelist:\s*$` 矛盾（带注释即静默空表）；D3 同款。设计意图（bare 键行）在其正则表述中明确，示例块为装饰性笔误。建议后续在 design.md D2 / D3 示例块去内联注释或在正文补「键行 [必须] 无行内注释」一句（本 change 不改 change 工件正文，仅在此留痕）。
- **记因③（并行漂移观察，非本 change 触碰面）**：终轮实跑新增映射断层 1 条（`退役/`，行「skill 新增/退役/重命名」）——来自同批并行 change `add-skill-lifecycle-doc-mapping` 新增映射行的分词产物；映射断层 3 / 叶缺 891 为 C11 / BC1 既有面，均不属 C4 孤立判据，不在本 change 验收范围。
- **记因④**：Q-4 类别计数自审计轮有树漂移（审计时 (b)12 + (c)9+3，现 (b) 子树 11 节点、`command.md` 已有入边；并行 change 增删文件所致）；29→0 判据以实跑为准，四类归零均成立。

## 3. 证据文件清单（本目录）

- `seed-tree-view-whitelist-tree-view-text-run1.txt`——任务 3.1 第一轮（AGENTS-audit.md 注记前）text 全量输出
- `seed-tree-view-whitelist-tree-view-text.txt`——任务 3.1 终轮（全部改动落盘后）text 全量输出
- `seed-tree-view-whitelist-tree-view.json`——任务 3.1 终轮 JSON 全量输出（含 `orphans[*].whitelisted` 标注，供抽检复核）
- `seed-tree-view-whitelist-check-norms.txt`——任务 3.2 check_norms 完整输出（errors=0 / warnings=12）
