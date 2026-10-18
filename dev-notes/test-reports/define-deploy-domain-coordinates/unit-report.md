# 单元测试报告 define-deploy-domain-coordinates

- 时间：2026-10-18
- 应用：andops
- 分支：feature/define-deploy-domain-coordinates（提交 be588ea，已并入 master 7c023ec）
- 档位（profile）：delivery
- 标准版本：1.7
- 对象：`norms/AGENTS-deploy.md`（D1–D5 坐标 / DNS 边界 / 读面三键）、`skills/and-machine-manage/**`（配置内容判据 + advisory）、`skills/and-env-ready/**`（归属检查 + M0 三键消费）

## 摘要

- 用例数：124（自动化用例）+ 10 项静态 / 契约检查
- 通过：124 + 10
- 失败：0
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass

## 明细

| 项 | 方法 | 结果 | 备注 |
|----|------|------|------|
| 泛解析供给与就绪判定 | `bash skills/and-machine-manage/tests/addressing.test.sh` | pass | pass=31 fail=0；含「配置对 + 解析失败 → PASS」 |
| 就绪读面三键契约 | `bash skills/and-env-ready/tests/read-face-contract.test.sh` | pass | pass=9 fail=0；pass / fail / 缺 `overall` / 非法 JSON 四态 |
| 共享模块与读面消费 | `python -m pytest skills/_shared/tests -q` | pass | 84 passed / 0 failed（含 `test_readiness_m0.py`） |
| 变更契约 | `openspec validate define-deploy-domain-coordinates --strict` | pass | valid |
| 规范一致性检查器 | `python skills/_shared/tests/check_norms.py .` | pass | errors 0 / warnings 0 |
| 基础定义不变量 | `check_base_definition.py` | pass | 0 处违规 |
| 声明面键 | `check_declaration_keys.py` | pass | 0 处缺失 |
| 共享契约动作动词 | `check_no_action_verbs.py` | pass | 0 处命中 |
| 默认常量散落 | `check_no_loose_defaults.py` | pass | 0 处命中（扫 34 文件） |
| `ns` 归一 | `check_ns_normalization.py` | pass | 0 处不符 |
| skill 残留守卫 | `check_skill_residue.py` | pass | 0 处命中 |
| skill 自引用守卫 | `check_skill_self_ref.py` | pass | 0 处命中 |
| 副本同步 | `check_skill_copy_sync.py` | pass | 0 处不一致 |

## 前置门禁判定（留痕）

- 入口门禁：`worktree_ops_gate.py --dir <worktree>` → `allowed=true`；门禁时刻为游离态 `HEAD`，随后落 `feature/define-deploy-domain-coordinates`。
- 完整性前置门禁（口径：命名 ∪ diff ∪ 工作树未提交 / 未跟踪，`worktree_branch_changes.py`）：`verdict=complete`，携带 2 个 change —— `define-deploy-domain-coordinates`（23/23）、`recast-and-machine-into-ai-native-capability`（32/32）→ 均 complete，放行，无需人判。
- 档位（profile）：默认 `delivery`；`layers` 按 `./norms/AGENTS-test.md` §一（unit 必跑）。
- 环境层适用性：`.opencode/andops.yaml` 声明 `env: skip` → 部署与系统内 / 端到端记「不适用（已声明 skip）」，unit 照跑。

## 覆盖率

- 泛解析：基域名守卫（缺失 / 非法字符 / 前导点 / 连续点）、配置内容判定（有 / 无映射行）、advisory（解析命中 / 未命中 / 不可解析）、幂等（内容一致跳过 / 不一致重写 / 缺 include 追加）。
- 读面：`overall=pass` + `host`、`overall=fail` + `reason` + `host`、缺 `overall` → SKIP、非法 JSON → SKIP。
- 未覆盖：真实目标机上的解析链与入口 JSON 全量形态（本项目 `env: skip`，不在本地承担）。

## 关键风险

1. **[中] D5 判据 A 的边界**：机器就绪以「泛解析配置内容一致」通过，服务未启动 / 解析失败仍 PASS（advisory 仅提示）；供给启动日志是唯一运行态留痕，后续若需收紧只改 `addressing_ready` 判据，不动规范边界。
2. **[中] 外部入口启用信号**：`and-env-ready` 以「项目侧引用 `BASE_DOMAIN`」判定启用外部入口；若项目以其它形式声明入口，`BASE_DOMAIN` 缺失可能漏判（`readiness-standards.md` 已记录该判定）。
3. **[低] 下游承接未完成**：`myagent` / `mynewapi` 未补三键前，M0 记 SKIP 而非误绿；承接清单当前落在 `design.md`，未按 `dev-notes/requirements` 约定落点（见一致性报告 SUGGESTION）。
4. **[低] 历史遗留（非本次引入）**：`recast-and-machine-into-ai-native-capability` 的 delta 仍指向旧 capability 名 `and-machine`（见一致性报告 WARNING）。

**最后更新**：2026-10-18 ｜ **版本**：1.0
