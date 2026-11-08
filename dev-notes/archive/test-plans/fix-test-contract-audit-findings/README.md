# 测试计划 fix-test-contract-audit-findings

- 时间：2026-11-02
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：feature/fix-test-contract-audit-findings（准出时固化）
- 档位（profile）：delivery

## 决策摘要

本变更是测试契约核对遗留修正，改动面横跨**门禁引擎**（`skills/_shared/worktree_merge_check.py` 值位折叠拦截 + `notes[]` 非阻断通道）、**入口装配**（`deploy/deploy.sh` 同构解析器补丁 + `evidence_emit` 注释改述）、**规范权威面**（`AGENTS-test.md` §1.3 / §3.2）、**模板与归档勘误**——与上一轮（declare-test-activation-and-carrier）同构的三层义务全部激活：unit 覆盖门禁引擎直改面（折叠用例 + 豁免/激活 notes 双分支），systest 重跑 `skills/_shared/tests` 与各 skill shell 套件回归，e2e 演练 + 入口契约测试覆盖 `deploy.sh` 装配直改面（解析器行为经入口实跑验证）。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: needed
```

## 分层映射与通过标准

| 层 × 被测单位 | stance | 通过标准 |
|---------------|--------|---------|
| 单元 × andops | needed | pytest `skills/_shared/tests` 全过（本轮 gate 侧 +3 折叠用例 +2 notes 分支用例；既有 148 用例零回归）；零失败、零错误、无空理由跳过 |
| 单元 × cli | needed | `npm ci` → `npm run build` → `node --test` 全过（本轮未动 cli 源码，回归锁）；跳过用例须有理由 |
| 系统内 × andops | needed | pytest `skills/_shared/tests` 重跑 + 全部 `skills/*/tests/*.test.sh` shell 套件 rc=0 |
| 端到端 × 项目 | needed | 部署域全动词演练（build → up → check → smoke → recycle ×2）+ 宿主侧入口契约测试全过——`deploy.sh` 解析器直改行为（折叠态 exit 1 带行号、合法态 exit 0）的回归锁 |

## 覆盖取舍

- **折叠拦截自证**：unit 层新增用例直接覆盖本轮 gate 扩集（`name: >` / `name: >-` / `carrier: |` 三形态 fail-closed 报行号）；入口侧同构行为不由 unit 断言（解析器在 deploy.sh 内嵌），由 e2e 入口契约测试与准出实跑（apply 期已验证：畸形 exit 1 / 合法 exit 0）兜底。
- **notes 通道自证**：unit 层双分支用例——unit / systest 双豁免 + 损坏声明 → `allowed=true` 且 `notes` 命中；激活层 + 损坏声明 → `reasons` 阻断且 `notes==[]`。notes 不进 `allowed` 判据（模块头契约）由同批用例锁定。
- **carrier 口径自证**：本轮 §3.2 收敛后，unit / systest 证据应携带 `carrier: shared-runner`、e2e 省略字段——归档证据将逐份核对（本轮实测已满足）。
- **静态检查不计入测试计数**：`bash -n`、`check_norms.py`、`check_skill_contracts.py`、`openspec validate` 判定静态属性，按 `./norms/AGENTS-test.md` §一 的测试对象边界 [禁止] 充当测试断言；作为附加检查记入 `report.md`，不计入 `summary.json` 计数桶。
- cli unit 历史上恒有 2 个跳过用例（有理由，收集方判 pass）；本轮通过标准为「跳过须有理由」，与 §3.2 跳过条款一致。

**最后更新**：2026-11-02 ｜ **版本**：1.0
