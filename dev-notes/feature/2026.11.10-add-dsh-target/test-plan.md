# 测试计划

## 覆盖取舍

- R-1 / R-2 / R-3 / R-4 / R-5 为本迭代验收范围，逐层覆盖。
- R-6（DSH 状态读取面）**不覆盖**：`add-dsh-state-reader` 未开工（任务 0/26），不在本迭代验收；其测试计划随该 change 独立编写。
- 清理器安全缺陷不在本迭代范围。

## 分层表态

| 层 | 是否 needed | 理由 | 覆盖 |
|---|---|---|---|
| unit | 是 | 宿主数据表、声明面根探测、manifest 结构、迭代绑定判定、路径集合助手均为纯函数/小模块 | R-1 R-2 R-3 R-4 R-5 |
| systest | 是 | CLI 装配面（`init --target dsh` / `update` 多宿主 / 幂等）需真实临时项目 | R-1 R-3 |
| e2e | 是 | 目标测试环境经 `deploy/deploy.sh` 部署后跑技能入口契约 | R-1 R-2 R-5 |

说明：三层一律经入口动词 `test --layer <层>` 执行（`deploy/deploy.sh test`），skill 内不自跑层。

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` 全绿；CLI `npm test` 全绿（含 `targets` / `dsh` / `manifest` / `update-targets` 四组新用例）。
- systest：`init --target dsh` 后 `.dsh/skills/and-*` 存在且无 `commands/`；双宿主 `update` 缺省覆盖两宿主，二次执行 `status=unchanged`。
- e2e：入口 `check --json` 就绪；技能入口契约 `0 处命中`（`check_skill_contracts.py`）。
- R-4/R-5 的判定类用例：`iteration_binding` 对「孤儿 change」与「声明了没做」fail-closed；旧格式迭代记 notes 不阻断；`removal` 档三件套 exempt。

## 填写规则

本文件收分层表态（unit / systest / e2e 是否 needed + 理由）与通过标准，逐项标注覆盖的 R 标识；不写测试用例正文（归测试代码与测试报告）。
