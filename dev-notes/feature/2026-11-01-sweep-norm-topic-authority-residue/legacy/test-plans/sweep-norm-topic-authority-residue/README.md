# 测试计划 sweep-norm-topic-authority-residue

- 时间：2026-11-01
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops[unit+systest] / cli[unit]，义务 4 份；e2e 恒项目一份）
- 分支：feature/sweep-norm-topic-authority-residue
- 档位（profile）：delivery（默认）
- 规范依据：IEEE 829（https://standards.ieee.org/standard/829-2008.html）· ISO/IEC 29119（https://www.iso.org/standard/79428.html）——引用权威源，团队增量见 `./norms/AGENTS-test.md` §三

## 决策摘要

本变更为纯规范修宪（回声层清扫）：修订 `norms/` 四个文件的指针化与 F5「测试下限」口径，零代码、零 `skills/`、`skip_specs: true`。上一轮证据（2026-10-27，指纹 `6ddde48`）因 merge master（`7881ba3`）树指纹变化全部过期，本轮为**同构重跑**。三层全激活的依据：

- **unit 必须激活（真实消费，非仪式）**：`skills/_shared/tests` 的结构检查器（`check_norms.py` 一族）机器读 norms 文本——本改的正是它们消费的对象；锚点解析、指针行格式、模态规则任何一处改坏都会被单元层逮住。
- **systest / e2e 激活（回归锁 + 同构可比）**：本轮未触 `deploy/` 与 `skills/`，集群域风险低；delivery 档默认全层，且与上一轮证据（unit 148+100、systest 17、e2e pass）保持同构，重跑结果可直接对照。

**与 F5 的边界说明（自查）**：本变更修的正是「纯文档 change 不适用测试下限」口径，但该口径约束的是 **tasks 内容边界**（无需塞测试任务），不豁免**门禁的计划表态义务**——计划照写、表态照表，本轮全 `needed` 是主动选择而非被钩子所迫。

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
| 单元 × andops | needed | pytest `skills/_shared/tests` 全过（含 norms 结构检查：锚点解析 / 指针行 / 模态 / 版本元数据）；零失败、零错误、无空理由跳过 |
| 单元 × cli | needed | `npm ci` → `npm run build` → `node --test` 全过（本轮未动 cli 源码，回归锁） |
| 系统内 × andops | needed | pytest `skills/_shared/tests` 重跑 + 全部 `skills/*/tests/*.test.sh` shell 套件 rc=0 |
| 端到端 × 项目 | needed | 部署域全动词演练（build → up → check → smoke → recycle ×2）+ 宿主侧入口契约测试全过 |

## 覆盖取舍

- **表态段自证**：本计划为 `extract_declared_stances` 的实跑对象——门禁解析本段后按三层 `needed` 对账四份证据（andops unit / cli unit / andops systest / e2e），任何一份缺失或指纹不符即阻断。
- **修宪自指**：本轮验证消费的 `AGENTS-test.md` §1.3 / §3.1 正是本轮修改的对象——计划格式与证据体例按修订后文本执行，即「修宪内容的第一次实跑」。
- **静态检查不计入测试计数**：`check_norms.py`、`check_skill_contracts.py`、`openspec validate` 属静态属性判定，按 `./norms/AGENTS-test.md` §一 边界 [禁止] 充当测试断言；作为附加检查记入 `report.md`，不计入 `summary.json` 计数桶。

**最后更新**：2026-11-01 ｜ **版本**：1.0
