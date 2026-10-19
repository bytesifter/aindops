# 验证流水线契约三轴复核 —— extract-verification-pipeline-contract

> 日期：2026-10-19；执行机：Windows；Python 3.12 / pytest 9.x。
> 范围：norm↔norm、norm↔skill、skill↔skill 三轴；只读复核 + 确定性检查，不运行目标机部署。

## 一、命令与结果

| 检查 | 结果 |
|------|------|
| `python skills/_shared/tests/check_norms.py . --format text` | `errors=0 warnings=0` |
| `check_base_definition.py` | 0 处违规 |
| `check_declaration_keys.py` | 0 处缺失 |
| `check_no_action_verbs.py` | 0 处命中 |
| `check_no_loose_defaults.py` | 0 处命中（扫 36 文件） |
| `check_ns_normalization.py` | 0 处不符（62 分支 × 2 前缀） |
| `check_skill_residue.py` | 0 处命中 |
| `check_skill_self_ref.py` | 0 处命中 |
| `check_skill_copy_sync.py` | 0 处不一致 |
| `check_verification_pipeline.py` | 0 处违规 |
| `python -m pytest skills/_shared/tests -q` | `101 passed` |

## 二、三轴复核

### 2.1 norm↔norm

| 项 | 判定 | 证据 |
|----|------|------|
| 顺序是否仍有强弱两版 | 否 | `AGENTS-test.md` §4.3 只保留 `[必须]` 单元先于构建；`AGENTS-deploy.md` §三 已删除 `test --layer unit` 的 `[推荐]` 顺序 |
| 是否仍有五步序列 | 否 | §4.3 的 1-5 序列已移除，只留顺序不变量与镜像 / 产物约束 |
| 「便宜在前」是否重复 | 否 | §1.2 的 `[推荐]` 已移除；§4.3 不再重复 |
| 规范引用 / 元数据 | 通过 | `check_norms.py` 0/0 |

### 2.2 norm↔skill

| 项 | 判定 | 证据 |
|----|------|------|
| skill 是否仍宣称「不依赖项目规范体系」 | 否 | `grep -rn "不依赖项目规范体系" skills/` 0 命中；5 个标准文件改为「规范语义依赖 AndOps 规范体系（根相对引用）」 |
| 引用基准是否声明 | 是 | 所有引用 `norms/AGENTS-*.md` 的 skill 文件均含「引用基准：AndOps 仓库根」；检查器 0 未声明 |
| 引用是否可解析 | 是 | 检查器 0 不可解析、0 章节锚缺失 |
| 规范是否反向依赖 skill 契约 | 否 | 规范只写不变量与接口，未增加指向 `verification-pipeline.md` 的 N→S 指针 |

### 2.3 skill↔skill

| 项 | 判定 | 证据 |
|----|------|------|
| 顺序权威数量 | 1 个 | `skills/_shared/references/verification-pipeline.md` §一 偏序 / §二 闭包 / §三 停止 / §四 证据点 |
| qualify 是否 unit 先于 build | 是 | `verify-standards.md` 步骤 6 = 单元（当前 worktree 本地），步骤 7 = 检出 + 部署 `build` / `up`；步骤 8 = systest / e2e |
| admit 是否 unit 先于 build | 是 | `integration-standards.md` §九 引用契约，unit 先在 master worktree 本地跑，环境步再 build / up / test |
| 旧 build-before-unit 句是否清除 | 是 | `check_verification_pipeline.py` 对 qualify 旧步骤块、admit §九旧句、admit `smoke` 档位的断言均为 0 命中 |
| 档位是否回到 skill | 是 | qualify 的 `layers` 映射、admit 的 `delivery` / `unit-only` 映射均在各自 skill；契约不认档位名 |

## 三、旧缺陷回归走查（静态）

| 场景 | 步骤状态序列 | 判定 |
|------|-------------|------|
| qualify，`layers=unit`，unit `fail` | `unit=fail` → `build=not_executed` → `up=not_executed` → `systest=not_executed` → `e2e=not_executed` | 通过：不构建；停止依据见契约 §三 与 verify-standards 步骤 6 |
| admit，`profile=unit-only`，unit `fail` | `unit=fail` → 环境步不执行；`build` / `up` / `systest` / `e2e` 记 `not_executed` | 通过：不构建；停止依据见契约 §三 与 integration-standards 档位映射 |
| qualify，`layers=unit`，unit `pass` | `unit=pass`；环境步按档位不选，证据按 test §1.3 表态 | 通过：unit-only 闭环 |
| admit，`profile=unit-only`，unit `pass` | `unit=pass`；`build` / `up` / `systest` / `e2e` 记 `not_executed`（profile unit-only） | 通过：档位映射与契约一致 |

## 四、残留与非目标

- **证据定义副本**（2N+1 / `summary.json` 字段 / 模板与门禁的第二份定义）仍在 qualify / admit / `test-report.md` 中；按 design 的 Non-Goals 另立 change。
- **deploy 规范点名 skill**（`and-machine-manage` / `and-env-ready` 等）未处理；另立裁决。
- **spec 第四份定义**（如 `and-feature-qualify/spec.md` 的证据段）未处理；另立 change。
- **清理流程副本**（admit / tidy / discard / safety）未处理；另立 change。
- qualify 的 `smoke` 档位名保留：它是「unit + 系统内关键路径」的范围档，不是入口 `smoke` 动词；本次按 design D4 只把 admit 的 `smoke` 改为 `unit-only`，其余命名收敛留待后续。
- `check_no_action_verbs.py` 的 docstring 已收窄到实际 4 串 denylist；`check_norms.py` 的 `base_dir` 死参数已删除，解析明确为根相对。

**最后更新**：2026-10-19
**版本**：1.0
