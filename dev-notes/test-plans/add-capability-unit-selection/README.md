# 测试计划：add-capability-unit-selection

> 本文件是 change `add-capability-unit-selection` 的 per-change 测试计划视图，
> 提取自迭代测试计划 `../../test-plans/add-runner-go-image/README.md`（R-1 行）。
> 迭代叙事仍为权威：本视图与母本漂移时以母本为准。层表态为本 change 的机器读承诺（`norms/AGENTS-test.md` §1.3）；
> 证据为分支级共享（同树指纹，G3 按 `norms/AGENTS-test.md` §3.1 对账）。

## 分层表态（机器读）

```test-stances
layer_stances:
# R-1 的契约守卫（check_skill_contracts.py）在 unit 层跑
- layer: unit
  stance: needed
# R-1 的 shell 套件（capability-selection：闭包 / risk 门 / --only --plan）在 systest 层跑——本 change 的真实宿主层
- layer: systest
  stance: needed
# 本 change 只改机器域供给选择表达面，无 ns 消费面，e2e 演练不触及该路径（见 reason）
- layer: e2e
  stance: not_needed
  reason: 只改机器域供给选择表达面（--only 选择集与 --plan 转发），无 ns 消费面，e2e 演练（空清单构建 / ns up / 入口契约测试）不触及该路径
```

## 覆盖映射（R 项 → 层）

| 需求 | unit | systest | e2e | 静态检查 |
|------|------|---------|-----|----------|
| R-1 能力单元选择 | `_shared` pytest（契约守卫 `check_skill_contracts.py`） | `capability-selection.test.sh`（闭包 / risk 门 / `--only --plan`） | — | `shell-syntax`（bash -n） |

## 通过标准

- **unit**：`andops` junit 全绿（失败 / 错误 = 0；跳过须带理由）；`code_fingerprint` 与被测树一致（分支级证据共享）。
- **systest**：`capability-selection` shell 套件逐条 `rc=0`（`suites.rc` 无失败行）。
- **e2e**：not_needed（见表态段 reason）。
- **静态检查**：`shell-syntax` 证据 `rc=0`（声明面已激活 → 证据缺失即阻断）。

## 覆盖取舍

- unit 承载契约守卫断言（mock 面）；systest 以真实脚本跑「tsv 声明 → 闭包展开 → 目标机执行」整链（本 change 改动的宿主层）。
- e2e 的消费面（ns Job 拉取 runner 镜像、入口契约）属迭代 R-2 范围，本 change 无 ns 行为，豁免。
