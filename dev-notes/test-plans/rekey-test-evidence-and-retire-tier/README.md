# 测试计划 rekey-test-evidence-and-retire-tier

- 时间：2026-11-01
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：feature/add-host-clean-skill（本 change 与该分支共存）
- 档位（profile）：delivery

## 决策摘要

本 change 修合并门禁的两处代理信号：证据寻址从「目录名 = change 名」改为按 `code_fingerprint` 在全库 `dev-notes/test-reports/*/latest/**` 内逐「层 × 被测单位」定位（目录名降为纯标签，输出新增 `evidence_source`），并删除门禁档位（`has_code_tasks` / `tier`），使测试计划的机器读表态段成为「是否测、测哪几层」的唯一通道（无计划即阻断；三层全 `not_needed` + 理由即等价原档位 1）。

改动面横跨**门禁引擎**（`skills/_shared/worktree_merge_check.py` 的 `resolve_evidence` / `layer_status` / `judge`）、**其单元测试**（`skills/_shared/tests/test_worktree_merge_check.py`）、**规范与 skill 指引**（`norms/AGENTS-test.md` §3.1/§3.2、`norms/AGENTS-openspec.md` §二、`and-feature-admit` 标准与 SKILL）以及**入口注释**（`deploy/deploy.sh` 的 `feat_dir`）。三层义务全部激活：unit 直测门禁引擎的寻址与判档删除，systest 重跑共享引擎与守卫套件做回归，e2e 覆盖入口证据落点与新判定在真实仓库形态下的连通（本次不改编排语义，故 e2e 取项目级证据齐备性）。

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
| 单元 × andops | needed | `pytest skills/_shared/tests/test_worktree_merge_check.py` 全过（含新增寻址用例：跨目录指纹命中 / 无命中定位 / 只扫 `latest/` / 多命中取第一 / 逐单位分处不同目录 / e2e 单文件形态；含删档位后的「无计划即阻断」与「三层全 `not_needed` 放行」）；零失败、零错误、无空理由跳过 |
| 单元 × cli | needed | `cli` 侧既有单元套件回归（本轮不动 `cli/` 源码，回归锁） |
| 系统内 × andops | needed | `pytest skills/_shared/tests` 全量（共享引擎 + 守卫）rc=0；`check_skill_contracts.py` / `check_norms.py .` / `check_verification_pipeline.py` / `check_skill_copy_sync.py` 均 exit=0；`skills/` 与 `.opencode/skills/` 副本 SHA256 全等 |
| 端到端 × 项目 | needed | 经标准入口对当前 worktree 实跑一次判定（`worktree_merge_check.py --dir . --change rekey-test-evidence-and-retire-tier`）：输出含 `evidence_source` / `plan_source`、不含 `tier`，单次耗时 < 1 秒（实测 0.31 秒，扫描 75 个 feature 目录），且本计划表态段被解析为三层 `needed` |

## 覆盖取舍

- **两条缺陷各有一个反向断言**：指纹寻址的反向断言是「把同一份证据放到与 change 名无关的目录仍被采信」（`test_evidence_resolved_across_feature_dir`）；删档位的反向断言是「漏写『实现』二字的 change 也必须有计划，否则阻断」（`test_no_plan_no_evidence_blocks_without_tier`）。只测正向会漏掉「机制还在按老路走」这种回归。
- **`runs/` 不在扫描面**：`test_evidence_runs_dir_ignored` 锁住「历史留档不得充当当前面」。这条是性能与语义的共同底线——扫 `runs/` 会让任意一轮旧证据冒充当前代码。
- **静态检查不计入测试计数**：`bash -n deploy/deploy.sh`、`check_norms.py`、`check_skill_contracts.py`、`check_verification_pipeline.py`、`check_skill_copy_sync.py`、`openspec validate` 判定的是「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 的测试对象边界 [禁止] 充当测试断言；作为附加检查记入 `report.md`，不计入 `summary.json` 计数桶。
- **e2e 只覆盖判定连通性，不重跑完整部署演练**：本 change 不动执行流（`deploy.sh` 仅注释降级），部署域身份未变；e2e 义务以「新判定在当前仓库真实形态下可跑通并给出可定位结果」为准，完整部署演练属 `and-feature-admit` 的 master 集成验证。
- **不设软豁免**：本轮三层全 `needed`——这正是被删掉的档位原本会用来抄近路的地方，自证时不走捷径。

**最后更新**：2026-11-01 ｜ **版本**：1.0
