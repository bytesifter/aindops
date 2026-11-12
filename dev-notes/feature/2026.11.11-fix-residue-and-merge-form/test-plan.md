# 迭代测试计划：2026.11.11-fix-residue-and-merge-form

- 分支：feature/fix-residue-and-merge-form
- 批次：2026.11.11

## 覆盖取舍

- 本迭代改 `skills/`（测试夹具、共享判定器、准入标准、模板）与 `deploy/project.yaml` 注释、`docs/roadmap.md` 两行；不改 `deploy/deploy.sh`，不产运行产物。
- **unit needed**：新判定器是纯 Python 模块，八例临时 git 仓可离线全跑；既有 `skills/_shared/tests` 是回归底座，不能因新增模块破坏。
- **systest needed**：F-19 的两个失败点就是 shell 套件（`registry-ui-surface` / `owner-gate`）；本机可用 Git Bash 离线先跑，目标机 `test --layer systest` 仍作为 28 套件集成证明。
- **e2e not_needed**：本迭代不碰入口动词、部署流程、镜像与运行态，e2e 六步无可观测差异；master 集成验证的 e2e 由 admit 侧另行决定，不属本迭代准出义务。
- 守卫三件套（`check_norms` / `check_skill_contracts` / `check_skill_copy_sync`）与 `local_copy_sync` 作为静态闸门，随各任务验证。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: not_needed
    reason: "不碰 deploy 入口、部署流程与运行产物；e2e 六步无可观测差异"
```

## 通过标准

- **覆盖 R-1**：Git Bash 下 `bash skills/and-machine-manage/tests/registry-ui-surface.test.sh` 与 `owner-gate.test.sh` 0 fail（`.dsh` 面）；`AM_RUI_MACHINES` 覆盖路径仍生效；目标机 systest 该组无回归。
- **覆盖 R-2**：`rg '\.opencode/machines' deploy/project.yaml .dsh/machines/101.env .dsh/machines/115.env skills/and-machine-manage/tests/observe-readonly.test.sh` 0 命中；`check_skill_contracts.py` 退出 0。
- **覆盖 R-3**：`python -m pytest skills/_shared/tests/test_worktree_merge_form.py -q` 八例全绿；CLI 对 `pending / already_merged / ok` 退出 0，对 `invalid / bypassed` 退出 1，对非 git / ref 缺失退出 2。
- **覆盖 R-4**：`integration-standards.md` §四/§五 文本含顺序与停纪律；`integration-report.md` 合并结果列含 `形态 ok` / `形态异常(<reason>)`；临时仓演练 `--no-ff` → `ok`、FF → `bypassed` 逐字段符合 design D6；`check_skill_contracts.py` 退出 0。
- **通用**：`python -m pytest skills/_shared/tests -q` 全绿无新增 skip；`local_copy_sync.py` 输出 0 处不一致；守卫三件套逐条 rc=0。
