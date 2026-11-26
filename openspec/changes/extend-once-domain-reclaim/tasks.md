# Tasks

## 1. 取值面

- [ ] 1.1 `norms/agents-defaults.yaml` 的 `deploy:` 段增 `tmp_reclaim_age_days`（默认值 + 注释：一次性域年龄门，单位天）。验收：YAML 可解析（`python -c "import yaml;..."` 通过），入口无该键时走内置兜底。

## 2. 入口扩面

- [ ] 2.1 `deploy/deploy.sh` `verb_prune` 增 `--scope images|tmp|all`；缺省 `images` 时行为与今天一致（候选空集 → `not_applicable`）。验收：`bash deploy/deploy.sh prune --dry-run` 输出与改动前同形。
- [ ] 2.2 `tmp` 面枚举 `~/.andops/tmp/andops/*` 与根级一次性件，按年龄门分类；`--dry-run` 逐条输出「路径 / 年龄 / 字节 / 归属域」，非空域与未过年龄门只列不删。验收：桩目录（造 2 个域 + 1 个根级件）下 dry-run 输出与预期一致。
- [ ] 2.3 `--yes` 才执行删除；执行后复核对象消失并输出四态（已回收 / 已不存在 / 不应删 / 失败）。验收：`--yes` 后清单递减，且每条有状态；非目标机执行 tmp 面记 `not_applicable`。

## 3. 过程规范

- [ ] 3.1 `norms/flow/AGENTS-deploy.md` §3.2 补 prune 的 tmp 面口径（指向 `norms/core/reclaim-contract.md` 的可删性表「一次性域」行）。验收：`check_norms.py` 0 error，且无判据正文复述。

## 4. 测试

- [ ] 4.1 `deploy/tests/entry-contract.test.sh` 增 prune `--scope tmp` 三例（空集 not_applicable / 有候选 dry-run / `--yes` 删除）。验收：契约测试全绿。

## 5. 真机验收（101）

- [ ] 5.1 目标机跑 `prune --scope tmp --dry-run`，把清单落本迭代证据。验收：清单含域目录与调试件，逐条年龄可读。
- [ ] 5.2 人工确认后 `--scope tmp --yes` 执行，再跑一次 dry-run。验收：残留清单递减（存量 23 项 → 剩余项可解释：非空域 / 未过年龄门）。

## Workflow follow-up

- 目标机执行前先把 dry-run 清单贴给机主确认（一次性删除属不可逆动作）。
