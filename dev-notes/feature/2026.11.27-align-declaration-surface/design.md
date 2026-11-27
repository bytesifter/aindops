# 迭代技术方案：align-declaration-surface

- 分支：feature/align-declaration-surface
- 批次：2026.11.27

## 背景与约束

- 规范已四层化（`norms/core|flow|team`），台账证据里的 `norms/AGENTS-docs.md` 等旧路径失效——本轮按实际路径 `norms/core/AGENTS-docs.md` 取材。
- 枚举权威在 `AGENTS-docs.md` §1.2 / §1.8；`layout.docs`（`agents-defaults.yaml`）与 `openspec/config.yaml` 的 context 是**投影**，根 `AGENTS.md` §六.5 / §三 要求投影不复制正文。
- 现有检查器六件在准出断言里逐个 exit 0；`check_norms.py` 的 `read_text` 用 `encoding="utf-8"`，BOM 不会报错而是静默留在首字符。
- `check_skill_contracts.py` 用 `read_text(...).split("---", 2)` 取 frontmatter，首字节 BOM 会让首行成 `\ufeff---` 而静默失效。
- 引擎 `worktree_merge_check.py` 的迭代页脚解析已按声明制（`**批次**` / `**change 清单**`）；`deploy/deploy.sh` 的 `iter_dir` 对「页脚无分支行 + 目录名唯一命中」放行。
- 冻结面：`openspec/changes/archive/`（24 件 BOM）与 `dev-notes/`（19 件 BOM）按 raw-evidence-contract 与「冻结报告不回改」不可改写。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | `reference/` 插在 `layout.docs` 的 `technical/` 之后、`concepts/` 之前 | 与 §1.2 枚举相对次序一致，未来任何树↔枚举对拍的最少噪声 | 追加到末尾——否决：顺序漂移会成为对拍噪声源 |
| D2 | context 参照系只做指针式增量（补 3 个落点） | 根 `AGENTS.md` §三 要求指针式；context 只需让 AI 取得到落点 | 抄 §1.8 整段——否决：重复权威，随规范改动腐化 |
| D3 | 旧恒等式清理统一改为「指向 §1.8 的指针」而非复述声明制 | §六.7 主题单一权威；避免三处新口径各自演化 | 在各处重写完整声明制——否决：复述即第二权威 |
| D4 | 新增独立 `check_bom_free.py`，受管面用**白名单** + 字节级判定 | 守卫面横跨 norms/skills/cli/docs，塞进 `check_norms` 名实不符；白名单天然不扫冻结面 | 三处各加一段——否决：同判据三份实现。黑名单——否决：随目录演进腐化且误伤证据面 |
| D5 | 接线点 = `verify-standards.md` §三 门禁表新增第 14 门（恒适用、红即停） | 该表是准出门禁的编排权威；admit 侧 T2 跑 qualify 证据天然继承 | 改迭代 `closeout-assertions.md` 六检查器清单——否决：那是产物，改它不传导 |
| D6 | 冻结面 43 件保持 BOM，不动 | 改写撞「[禁止] 历史重写」与「冻结报告不回改」 | 全仓清零——否决：违反自有红线 |
| D7 | 消费端 BOM 宽容（`ledger.py` 等）不在本轮 | 涉多处 `read_text` 口径裁决，属另一对象 | 并入本轮——否决：对象不同、扩面失控 |

## 关键取舍

- **守卫覆盖面 vs 误伤冻结面**：选白名单，代价是新增受管目录须同轮加白名单（已写入脚本 docstring 作为已知约束）；换来的收益是永不误报归档工件与证据面。
- **声明面同步 vs 机械对拍**：本轮只同步文本，不引入 `layout.docs` ↔ 层 2 枚举的自动对拍（解析规则成本大于当前收益），记为可选项。
- **迭代 README 不含 `**分支**` 行**：按声明制落地；引擎与入口均支持「页脚无分支行 + 目录名唯一」形态，已实测放行。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 下游项目（经 `and update` 分发） | 默认 docs 布局新增 `reference/` 目录 | 否 | 无（随分发自动生效） |
| 下游项目（经 `and update` 分发） | 新增 BOM 守卫脚本与准出门禁第 14 门 | 否 | 无（随分发自动生效） |

**最后更新**：2026-11-27
**版本**：0.1
