# Tasks

## 1. 取值面

- [x] 1.1 `norms/agents-defaults.yaml` 的 `deploy:` 段增 `tmp_reclaim_age_days: 7`（含消费面与语义指针注释）。验收：YAML 可解析；入口缺键时 `def_deploy_tmp_age_days` 兜底 7（实测 `prune --scope tmp` 使用 7 天年龄门）。

## 2. 入口扩面

- [x] 2.1 `deploy/deploy.sh` `verb_prune` 增 `--scope images|tmp|all`（缺省 `images`）；`images` 面行为与今天一致（候选空集 → `not_applicable`）。验收：`bash -n` 通过；`--scope images` 路径经既有契约用例（20-d 空集）间接覆盖。
- [x] 2.2 `tmp` 面枚举 `~/.andops/tmp/andops/*` 域目录与 `~/.andops/tmp/` 根级一次性件，按年龄门分类；`--dry-run` 逐条输出「路径 / 字节 / mtime」，非空域与未过年龄门只列不删。验收：假 `ANDOPS_HOME` 实测——2 个旧候选被列出、`domain-new` 与 `fresh.log` 未入列。
- [x] 2.3 `--yes` 才执行删除；执行后逐条输出四态（已回收 / 已不存在 / 失败）。验收：实测 `--yes` 后旧域与旧件删除、新件与新域保留，汇总行 `已回收=2 已不存在=0 失败=0`；非目标机（父目录不存在）记 `not_applicable`。

## 3. 过程规范

- [x] 3.1 `norms/flow/AGENTS-deploy.md` §3.2 增 `prune --scope tmp` 的一次性域面（年龄门 / dry-run / 非目标机 not_applicable / 不混判）。验收：`check_norms.py` 0 error，且为判据精化 + 指针（不换镜像判据）。
- [x] 3.2 `deploy/README.md` 的 `prune` 行同步扩面说明与年龄门键。验收：grep 命中 `--scope tmp`。

## 4. 测试

- [x] 4.1 `deploy/tests/entry-contract.test.sh` 增组 (20)「prune --scope tmp」9 条（dry-run 列出 / 未删 / `--yes` 回收 / 新件保留 / 新域保留 / 非法 scope 拒跑 / 空集 not_applicable）。验收：`bash -n` 通过；组 (20) 以等价最小 harness 隔离实跑 **pass=9 fail=0**（与组 (19) 合并 23 条全绿）。

## 5. 真机验收（101）

- [x] 5.1 目标机跑 `prune --scope tmp --dry-run`，把清单落本迭代证据。验收：清单含域目录与调试件，逐条年龄可读（**已执行**：目标机 dry-run 列 12 项 / 约 1.7 MB，全部过 7 天年龄门）。
- [ ] 5.2 人工确认后 `--scope tmp --yes` 执行，再跑一次 dry-run。验收：残留清单递减（存量 23 项 → 剩余项可解释：非空域 / 未过年龄门）。

## Workflow follow-up

- 5.1 / 5.2 属**目标机不可逆删除**，须机主确认后执行；未执行前本 change 的这两条保持未勾选，准出时按 `not_executed` 记并单列（[禁止] 以本地假 `ANDOPS_HOME` 用例冒充真机验收）。
- 目标机执行前先把 dry-run 清单贴给机主确认（不可逆动作）。
