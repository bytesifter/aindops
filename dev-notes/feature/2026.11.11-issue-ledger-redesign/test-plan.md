# 迭代测试计划：2026.11.11-issue-ledger-redesign

- 分支：issue-ledger-redesign
- 批次：2026.11.11

## 覆盖取舍

- 本迭代改文档 / 规范 / skill 标准 / 一个 Python checker 与其测试，无运行时代码、无接口、无镜像、无部署面变化。
- `unit` **needed**：checker 是新代码（`skills/_shared/tests/check_issue_ledger.py`），必须由单测与全量 pytest 兑现；qualify 经入口取证。
- `systest` / `e2e` 显式 `not_needed`：无接口与运行产物变化，系统内与端到端无新增可观测行为。
- 静态检查按声明面 `static_checks: shell-syntax` 照常执行（独立于层表态）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: not_needed
    reason: "无接口、无部署面与运行时产物变化，系统内无可观测行为需要验证"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目且本轮无镜像 / 入口变化，端到端演练无新增对象"
```

## 通过标准

- **覆盖 R-1（roadmap 指针 / 台账存在）**：`docs/roadmap.md` 匹配 `^\| F-` 行数为 0，§7.1 指针指向 `../dev-notes/issues.md`；台账含开放表 + 已关闭索引。
- **覆盖 R-2（常驻页规则）**：`norms/AGENTS-docs.md` §1.8、`norms/agents-defaults.yaml` `layout.dev_notes`、`dev-notes/README.md` 均含 `issues.md` 落点；`check_norms.py .` 退出 0。
- **覆盖 R-3（单写者口径）**：qualify / admit 两份 standards 的 §八均以 `dev-notes/issues.md` 为落点且不复制 schema；`check_skill_contracts.py` / `check_skill_copy_sync.py` 退出 0。
- **覆盖 R-4（存量迁移）**：台账 ID 恰为 `F-01`…`F-28` 且无重复；开放项领域 / 优先级 / 状态 / 去向齐全；关闭项（F-11 / F-17 / F-18）带关闭依据与日期。
- **覆盖 R-5（checker 与回归）**：`python -m pytest skills/_shared/tests/test_check_issue_ledger.py -q` 全绿；`check_issue_ledger.py .` 对迁移后台账 rc=0、对造坏样例 rc≠0；`python -m pytest skills/_shared/tests -q` 全绿。
- **静态检查**：`shell-syntax` rc=0 且 `code_fingerprint` 同树。
- **通用**：`check_verification_pipeline.py` 退出 0；证据 `code_fingerprint` 与准出树一致。
