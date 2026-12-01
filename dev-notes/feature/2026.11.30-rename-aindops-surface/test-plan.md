# 迭代测试计划：2026.11.30-rename-aindops-surface

- 分支：dsh-b04e8bb3-1166
- 批次：2026.11.30

## 覆盖取舍

- **R-1 技能前缀**：28 目录 + frontmatter + 副本由 `check_skill_contracts` / `check_skill_copy_sync` + `npm test` 覆盖（unit）。
- **R-2 CLI 命令**：`npm test` 125 例 + `aind --version` + 活跃面命令残留扫描（unit）。
- **R-3 项目文件**：`upgrade.test.mjs` 的声明 / 清单 / 技能迁移用例 + 目标项目逐项核验（unit + 手工）。
- **R-4 一次性迁移**：dry-run 零写入、备份、守恒、幂等用例（unit）。
- **R-5 守卫**：checker 全量 + retired 台账（unit）。
- **systest**：目标机 shell / 部署入口面（`bash -n`、entry-contract）本轮未在本机执行，须目标机复跑；目标项目迁移已在八仓实测并留备份。
- **e2e**：本轮执行：按 `build → up → check → smoke → recycle` 全动词演练 + `entry-contract.test.sh`，整项目一份 e2e 证据（`test-reports/latest/e2e/`）。用户 2026-11-30 确认「测试都要进行」，不再按「无运行时行为变更」豁免。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "技能前缀 / CLI / 清单 / upgrade / checker 均可离线断言；npm test + 检查器套件"
  - layer: systest
    stance: needed
    reason: "目标机 shell / 部署入口与目标项目迁移须在真实机器复跑；本机无 bash/WSL，本轮只做离线与迁移实测"
  - layer: e2e
    stance: needed
    reason: "用户 2026-11-30 确认全测试；e2e 部署域全动词演练（build/up/check/smoke/recycle + entry-contract）纳入本轮证据义务"
```

## 通过标准

- unit：`npm test` 125/125；`check_norms` errors=0；`check_skill_contracts` 0；`check_core_snapshot` 绿；`check_skill_copy_sync` 0；`check_docs` / `check_bom_free` / `check_stray_files` / `check_declaration_keys` / `check_declaration_uniqueness` / `check_report_schema --type qualify` 全绿。
- systest：目标机 `bash -n` 与 `deploy/tests/entry-contract.test.sh` 离线组 rc=0；目标项目 `aind list` 正常。
- e2e：目标机 `deploy/deploy.sh test --layer e2e --env test` rc=0，`test-reports/latest/e2e/summary.json` status=pass；`build/up/check/smoke/recycle` 全链路幂等重入成功；`entry-contract.test.sh` rc=0。
