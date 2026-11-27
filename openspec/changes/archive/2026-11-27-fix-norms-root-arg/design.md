# Design

## Context

- `check_norms.py` 的位置参数是**规范体系根**（含根 `AGENTS.md` 与 `norms/` 的那一级；用法见 `:15-17`，参数声明 `:623`），`norm_files()` 只收 `<root>/AGENTS.md` 与 `<root>/norms/` 下递归的规范文件（四层布局 = `norms/core|flow|team/`）。
- `main()` 在 `:633` 直接 `norm_files(root)`，不校验根形态；根不对时 `files` 为空，各检查逐条报「文件缺失」，实测 23 条。
- 两处文档缺陷：`integration-standards.md:142`（§8.4 命令）、`verify-standards.md:38/:39`（§三门表两个 `12`）。
- 既有消费按「非零即红」：`test_check_norms.py:21` 断言 rc=0；收口套件与 `and-norm-audit` 均以退出码判定。

## Goals / Non-Goals

**Goals**：标准字面可执行（`check_norms.py .` → rc=0）；传错根只报一条可执行错误；门号唯一可引用。

**Non-Goals**：不改任何检查项与判据；不让 `check_norms.py` 把 `norms/` 当合法根；不重排全部门号（只去重）；不改 `and-norm-audit` 的调用形态。

## Decisions

### D1 文档参数改为 `.`，并把参数口径写死

`integration-standards.md` §8.4 命令改为 `python skills/_shared/tests/check_norms.py .`，并补一句「参数 = 仓库根（含根 `AGENTS.md`），不是 `norms/`」。

- 理由：根目录的定义由检查器用法行给出（`:15`），文档与用法一致才可执行。
- 备选：让 checker 兼容 `norms/` 子目录——否决：同一参数两种语义会稀释「根」的定义，且 `norms/` 下没有根 `AGENTS.md`，层归属检查无从判定。

### D2 checker 前置断言 + 退出码 2（用法错误）

在 `main()` 里、`norm_files()` 之前断言 `(root / "AGENTS.md").is_file()`；不成立 → 输出**单条** finding（`severity=error`，issue = 「给定根不含根 AGENTS.md（疑似传了 norms/ 子目录）：请传仓库根」）并 `return 2`。

- 理由：用法错误与判定红必须可分（rc=2 vs rc=1）；单条 finding 防止执行者把「路径错」读成「规范缺」。
- 备选：warning + 继续跑——否决：仍会产出 22 条误导性红，等于没修。

### D3 门号去重：`C 实例存在` 保持 12，`副本同步结果` 改 13

- 理由：12 已被 SKILL 义务段与 `create-lifecycle-json-at-qualify` 引用，改它需要连带改引用；13 是新增门号的自然位置。
- 备选：整表重排——否决：引用面更大且无收益。

## Risks / Trade-offs

- [Risk] 下游把 rc=2 误读为「检查器崩溃」→ 缓解：stderr 同时输出用法说明，报告侧按「用法错误」记账；rc=1 的「规范红」语义不变。
- [Trade-off] 只断言根 `AGENTS.md` 存在，不校验更深的目录布局 → 接受：布局问题仍由各检查项自身报（此时根已正确，报错可信）。

## Migration Plan

1. checker 前置断言 + `test_check_norms.py` 两用例（`norms` → rc=2 / findings=1；`.` → rc=0）；
2. 改 `integration-standards.md` §8.4 命令与口径句；
3. `verify-standards.md` §三门号去重并同步门表内引用；
4. 复跑两形态复核。

回滚：删除前置断言即回到现状；文档改动可逆，无数据迁移。
