# 迭代测试计划：2026.11.30-restate-product-definition

- 分支：dsh-b04e8bb3-1166
- 批次：2026.11.30

## 覆盖取舍

- **R-1 定义句 / 五环主语**：由 `check_docs` 与产品名残留守卫覆盖（unit，成本低、判据直接）。
- **R-2 载体改名**：`cli npm test`（122 例）+ `check_norms` / `check_skill_contracts` / `check_core_snapshot` / `check_skill_copy_sync` + 产品名残留守卫（unit）；覆盖正文 / 常量 / 快照 / 副本四面。
- **R-3 旧名读兼容**：`cli npm test` 的旧声明 / 旧环境变量 / 旧主目录回退用例 + `test-reports/migration-home.log` 守恒证据（unit）。
- **R-4 历史面 / 协议保留**：`test_product_name_residue.py`（历史面与兼容行不报红、活跃面报红）（unit）。
- **R-5 迁移指引**：`check_docs` 链接检查 + 指南段落存在性（unit）。
- **systest**：`deploy/tests/entry-contract.test.sh` 离线组与 `static_checks` 的 `bash -n` 须在目标机执行（本机无 bash），验证部署入口改名未破坏契约；必做。
- **e2e**：不再跑：本轮无运行时行为变更（改名 / 文案 / 常量），e2e 是部署域全动词演练，重跑成本高于风险，按「验证成本 x 风险」豁免。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "CLI 兼容读与检查器断言是本轮行为面主证据；命令 npm test + check_* 套件可离线跑"
  - layer: systest
    stance: needed
    reason: "部署入口 deploy.sh 与契约测试的 shell 面只能在目标机执行（本机无 bash/WSL），systest 层承载 shell-syntax 静态检查与 entry-contract 离线组"
  - layer: e2e
    stance: not_needed
    reason: "无运行时行为变更（改名 / 文案 / 常量），e2e 部署域全动词演练重跑成本高于风险；人判 2026-11-30"
```

## 通过标准

- unit：`cli npm test` 全绿（≥122 pass / 0 fail）；`check_norms` errors=0；`check_skill_contracts` 零命中；`check_core_snapshot` 绿；`check_skill_copy_sync` 0 不一致；`check_docs` / `check_bom_free` / `check_stray_files` / `check_declaration_keys` / `check_declaration_uniqueness` / `check_report_schema --type qualify` 均绿；`test_product_name_residue.py` 3 例全绿（守卫零残留）。
- systest：`deploy/tests/entry-contract.test.sh` 离线组全绿；`static_checks` 的 `bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh` rc=0。
- e2e：按表态豁免，记 `not_applicable`。
