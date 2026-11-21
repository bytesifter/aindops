# Proposal：fix-check-json-arg-position

## Why

台账 F-91（评分 59 [3,4,1,3,4] / P1，已派发本 change，承接迭代 2026.11.20-skill-input-hardening；`dev-notes/issues.md`）：`check --json` 参数位序缺陷——标准文档形态 `check --env <env> --json`（`skills/and-feature-qualify/references/verify-standards.md` §六 ensure-ready 条款）在环境就绪时**零输出**。缺陷机制：入口主解析器遇 `--env` 即 `break`（`deploy/deploy.sh:1823`，`AM_JSON` 不置位），`verb_check` 的就地 JSON 判定只认 `${1}` 精确匹配（`deploy/deploy.sh:522`，此时 `$1`=`--env`）→ 静默降级文本通道，就绪时 stdout 为空；消费方按标准形态取不到就绪读面，易被误判「无运行时」或跳过就绪判定，就绪面可读性依赖参数顺序（首参形态 `check --json --env <env>` 才可得，如 `skills/_shared/scripts/env-ready/check.sh:312`）。证据：`dev-notes/feature/2026.11.18-recycle-chain-convergence/test-reports/qualify-report.md` 偏差记账 #2 与实施发现去向 #2。该缺陷自 2026-11-04（`align-language-norm-mechanisms` W3 首例）起被多轮独立复现，每轮以「调换参数序」记账绕行；同款兜底先例已在仓内：`verb_recycle` 于自身参数循环内置位 `AM_JSON`（`deploy/deploy.sh:1599`）。

## What Changes

- **实现**：`deploy/deploy.sh` 的 `verb_check` 增全参数扫描——`--json` 改为与 `verb_recycle` 兜底（`deploy/deploy.sh:1599`）同款的一行修（verb 层循环内兜底置位 `AM_JSON=1`，`--env` 跳过取值），`--json` 任意位序（含标准形态 `--json` 在后）均可取到就绪读面。
- **契约**：`deploy/tests/entry-contract.test.sh` 增 (16) 组离线契约断言——标准文档形态产出单对象 JSON 读面 + 首位形态等价回归守卫 + `verb_check` 全参数扫描源码形态守卫（防回潮）。
- **文档**：`deploy/README.md` 入口动词契约 `check` 行注明标准形态 `check --env <env> --json` 与 `--json` 位序无关（入口契约权威与消费方标准形态对齐）。
- 台账 F-91 随本 change 准入关闭（去向列已登记 `fix-check-json-arg-position`）。

## Capabilities

（本仓 `openspec/` 不承载 specs（`AGENTS.md` §六.9）；`.openspec.yaml` 已声明 `skip_specs: true`——本 change 为入口脚本一行修 + 契约断言，无 spec 级行为变化，`openspec/changes/fix-check-json-arg-position/` 下 [禁止] 创建 specs/ 或任何 spec delta。）

### New Capabilities

（无）

### Modified Capabilities

（无）

## Impact

- `deploy/deploy.sh`：`verb_check` 顶部增一处全参数扫描循环（约 5 行）；行为面：标准形态 `check --env <env> --json` 从此产出就绪读面 JSON；未知参数 fail-fast（同款 `verb_recycle` 形态）。
- `deploy/tests/entry-contract.test.sh`：(16) 组离线断言（复用既有 PATH 桩基建，桩面扩展 `verb_check` 调用面）。
- `deploy/README.md`：`check` 行一行注明（上游文档同步）。
- 消费方零改动：`skills/and-feature-qualify/references/verify-standards.md` §六 ensure-ready 已按标准形态写（本 change 是入口补齐对齐）；`skills/_shared/scripts/env-ready/check.sh` 首位形态行为不变（回归守卫覆盖）。
- 台账：F-91 关闭随本 change 准入登记（归口 admit 归档阶段，tasks 不承载）。

**上游引用（细化链，`norms/AGENTS-project.md` §6.3）**：上游 = 台账行 F-91（`dev-notes/issues.md`）+ 入口契约（`deploy/README.md` 动词表；跨项目契约 `norms/AGENTS-deploy.md` §三 `check --json` 就绪读面）；消费方标准形态 = `skills/and-feature-qualify/references/verify-standards.md` §六 ensure-ready。愿景（`docs/roadmap.md`）与架构（`docs/architecture/`）不受本修正影响，无同步义务；技术方案层不存在（常规 bugfix 修正，显式标注该层不存在，不作硬性缺失）。
