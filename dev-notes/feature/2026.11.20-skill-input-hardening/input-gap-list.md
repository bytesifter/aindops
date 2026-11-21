# 入参表缺口清单（F-117 · change make-skill-inputs-executable 4.1 取数产物）

## 结论

- 扫描面 = 28 个 `and-*` `SKILL.md`（`openspec-*` 9 个不在面内，入参走 CLI 参数）。
- **实施前共性缺口**：28 份全部有「入参」章与表，但表格只有 `参数 / 含义 / 默认` 三列——缺 `必填`、`类型`、`引擎绑定`、`缺席行为` 四列；「引擎绑定」列不存在 ⇒ I6c 无从判定（0 条绑定，即「写了没人认」）。
- **实施后**：28 份全部达六列（列齐 / 取值闭集 / 绑定可解析或显式「不适用」），`check_skill_contracts.py` 0 处命中。

## 处置型优先族（4.2 指定 7 个，先补）

| skill | 实施前缺口 | 补法 | 引擎绑定落点（真实参数） |
|-------|-----------|------|--------------------------|
| `and-env-tidy` | 缺四列；`idle_days` 未与引擎参数关联 | 六列表 + 缺席行为闭集 | `worktree_classify.py --idle-days`（`recycle_scope` 无引擎面 → 不适用） |
| `and-feature-discard` | 缺四列；无引擎面 | 六列表 + 显式「不适用」 | `不适用（无引擎消费面）`（候选消费报告，不自跑引擎参数） |
| `and-env-inspect` | 缺四列 | 六列表 | `worktree_classify.py --idle-days`（`recycle_scope` → 不适用） |
| `and-feature-inspect` | 缺四列 | 六列表 | `不适用（无引擎消费面）` |
| `and-worktree-audit` | 缺四列；L0 参数面未声明 | 六列表 + 扫描型红线（已在上一 change 落） | `worktree_inventory.py --master-dir` / `--project` |
| `and-feature-qualify` | 缺四列 | 六列表 | `worktree_merge_check.py --profile`（`layers` → 不适用） |
| `and-feature-admit` | 缺四列 | 六列表 | `worktree_merge_check.py --profile` / `--change` |

## 全量清单（28）

| skill | 实施前缺口 | 补法 | 处置型 | 引擎绑定落点 |
|-------|-----------|------|--------|--------------|
| `and-article-validate` | 缺四列 | 六列表；`--sources` 显式不适用 | 否 | `and-article-validate/engine.py --ruleset` / `--fix` |
| `and-design-audit` | 缺四列；无引擎面 | 六列表 + 显式不适用 | 否 | `不适用（无引擎消费面）` |
| `and-env-diagnose` | 缺四列 | 六列表 | 否 | `scripts/env-ready/check.sh --json` |
| `and-env-fix` | 缺四列 | 六列表 | 否 | `scripts/env-ready/check.sh --json` |
| `and-env-warm` | 缺四列 | 六列表 | 否 | `scripts/env-ready/check.sh --json` |
| `and-feature-assess` | 缺四列 | 六列表；`base` 显式不适用 | 否 | `and-feature-assess/scripts/assess.py` 各参 |
| `and-implementation-audit` | 缺四列；无引擎面 | 六列表 + 显式不适用 | 否 | `不适用（无引擎消费面）` |
| `and-iteration-draft` | 缺四列；无引擎面 | 六列表 + 显式不适用 | 否 | `不适用（无引擎消费面）` |
| `and-localenv-clean` | 缺四列；19 个声明型参数 | 六列表（解析链留散文） | 否 | `不适用（无引擎消费面）` |
| `and-localenv-migrate` | 缺四列；`target` 必填 | 六列表（`target` 必填 + 停止） | 否 | `不适用（无引擎消费面）` |
| `and-machine-observe` | 缺四列 | 六列表 | 否 | `scripts/observe/observe.sh --machine/--json` |
| `and-machine-provision` | 缺四列 | 六列表（4 行） | 否 | `scripts/provision/provision.sh` 各参 |
| `and-machine-repair` | 缺四列 | 六列表 | 否 | `scripts/provision/provision.sh` 各参 |
| `and-machine-retire` | 缺四列 | 六列表 | 否 | `scripts/reclaim/retire.sh --machine` |
| `and-norm-audit` | 缺四列 | 六列表（位置参数形态） | 否 | `_shared/tests/check_norms.py <仓库根>` |
| `and-requirement-harvest` | 缺四列；无引擎面 | 六列表 + 显式不适用 | 否 | `不适用（无引擎消费面）` |
| `and-upstream-audit` | 缺四列 | 六列表（位置 + 参数混合） | 否 | `and-upstream-audit/lint.py <change目录>` / `--layers` |
| `and-workitem-close` | 缺四列 | 六列表（`id` / `change` 必填 + 停止） | 否 | `ledger.py --ledger/--item/--change` |
| `and-workitem-dispatch` | 缺四列 | 六列表（`feat_dir` / `items` 必填） | 否 | `ledger.py --feat-dir/--item/--ledger` |
| `and-workitem-grade` | 缺四列 | 六列表（`id` 必填） | 否 | `ledger.py --ledger/--item` |
| `and-workitem-register` | 缺四列 | 六列表（`input` 必填；`input` 无引擎面） | 否 | `ledger.py --ledger` |

## 取数说明

- 引擎候选由 `SKILL.md` 内引用的仓库内脚本（`skills/**/*.py|*.sh`、`deploy/**`）与各脚本真实参数面（`add_argument` / `case --x)` / `= "--x"`）机械提取；注释里的字样不计命中。
- `不适用（无引擎消费面）` 一律在**具体参数行**上标注含义（该参数由模型按标准驱动解释，无脚本参数消费），[禁止] 用它掩盖真实参数。
