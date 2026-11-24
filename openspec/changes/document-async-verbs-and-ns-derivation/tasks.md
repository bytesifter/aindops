# Tasks

## 1. 文档面：ns 派生与 `--branch` 缺省

- [x] 1.1 在 `deploy/README.md` 的「流水线顺序与 ns 自举」节（`:34-38`）之后新增「ns 派生与 `--branch` 缺省」小节，四条要素齐备：派生公式与归一（指 `deploy/deploy.sh:254-263`、`deploy/project.yaml:14` 与 `:18`）、缺省填充（指 `deploy/deploy.sh:1906-1907`）、detached 后果（`andops-detached-<HEAD 短 SHA>` 与提交侧 `andops-master` 不一致）、可执行处置（`wait --job <句柄> --branch master`、`test --collect --job <句柄> --branch master`）。验证：`grep -n 'HEAD 短 SHA' deploy/README.md` 与 `grep -n 'detached-' deploy/README.md` 均命中，且逐条人工核对四要素在位；[禁止] 副本 `./norms/AGENTS-deploy.md` §四 的规则正文，规则本体只留指针。
- [x] 1.2 同节写明 `--branch` 在分发层已填缺省（`deploy/deploy.sh:1906-1907`），因此「不传」不报缺参而是静默按当前树派生，detached 树下才与提交侧不一致；口径覆盖所有接受 `--branch` 的动词（`up` `:519`、`test` `:1163`、`wait` `:1514`、`recycle` `:1676`），并在 `wait` 行（`deploy/README.md:28`）行尾加一句指向本小节的指针。验证：`grep -n '分发层' deploy/README.md` 命中；`grep -n '缺 --branch' deploy/README.md` 零命中（[禁止] 把 `--branch` 写成必填报错项——`deploy/deploy.sh:1522` 的守卫正常路径不可达）。
- [x] 1.3 更新 `deploy/README.md` 页脚（`:57-58`）：`最后更新` 字段改为实施当日，`版本` 字段 1.4 → 1.5（`./AGENTS.md` §六.2 的元数据义务）。验证：`tail -3 deploy/README.md` 显示新日期与 `1.5`，且两字段各只出现一次。

## 2. 帮助面：`usage()`

- [x] 2.1 在 `deploy/deploy.sh:30` 的 `test` 行补异步提交与收证形态（`--async` / `--collect --job <句柄>`），排版与既有 `usage` 一致；[禁止] 写行为细节或超时、退出码等语义。验证：`sed -n '26,34p' deploy/deploy.sh` 中 `test` 行同时含 `--async` 与 `--collect`。
- [x] 2.2 在同一段（`test` 行之后、`smoke` 行之前）新增 `wait --job <句柄> [--branch <分支>] [--max-wait N] [--timeout S] [--json]` 行，动词顺序与分发表（`deploy/deploy.sh:1910-1917`）一致。验证：`grep -n 'wait --job' deploy/deploy.sh` 命中 `usage` 段；`usage` 中的动词行数 = 8（build / up / check / test / wait / smoke / recycle / prune）。
- [x] 2.3 在 `deploy/tests/entry-contract.test.sh` 新增 `usage` 关键词断言：入口 `--help` 退出 0 且输出同时含 `wait` 与 `--collect`；[禁止] 断言全文或逐行文本（防措辞变动即红）。验证：单跑该断言组为绿；`deploy/tests/entry-contract.test.sh` 其余组不回归。`<!-- window -->`

## 3. 入口提示（已裁决采纳，2026-11-24；无条件组）

- [x] 3.1 新增纯函数 `detached_branch_hint`（输入 `BRANCH` 与派生 `ns`，输出空串或一行提示文本；触发条件 = `BRANCH` 匹配 `^detached-[0-9a-f]{7,}$`），置于 `verb_wait` 前的辅助区；函数不得调用 git、不得改变全局状态。验证：`AM_LIB_ONLY=1` 载入后直调，`detached-abc1234` 返非空、`feature/x` 与 `master` 返空（可用 `deploy/tests/entry-contract.test.sh` 的 (8) 组直测法）。
- [x] 3.2 在 `deploy/deploy.sh:1558`（`wait` 的 NotFound 首轮）与 `:1209`（`test --collect` 的 NotFound）两处 `die` 的**括号处置**按 3.1 的结果二选一改写：命中 → 「当前树为 detached：HEAD `<短SHA>`，ns 由缺省派生，与提交侧不同——请显式传 `--branch <提交分支>`（T2 场景为 `--branch master`）」；未命中 → 原文案「核对 --branch 与提交分支一致」不动。[禁止] 追加第二行（会与原文案自相矛盾）、[禁止] 改动 `不在预期 ns` 关键串、[禁止] 改退出码、[禁止] 新增 `stdout` 输出（`die` 走 `stderr`，`./norms/AGENTS-deploy.md` §3.1）。验证：`grep -c '不在预期 ns' deploy/deploy.sh` 仍为 2；`bash -n deploy/deploy.sh` 通过；`grep -n 'detached_branch_hint' deploy/deploy.sh` 命中 3 处（定义 + 两处调用）。
- [x] 3.3 契约测试新增 (10-e) 场景：以 `--branch detached-abc1234` 触发 NotFound 桩，断言 `stderr` 含「detached」与「--branch」关键句；`test --collect` 侧按 (11) 组既有场景结构补同类断言。验证：新增断言绿，(10-a)~(10-d) 与 (11) 组不回归（它们全部显式传 `--branch`，走未命中分支、文案不变）。`<!-- window -->`

## 4. 集成验证

- [x] 4.1 `bash -n deploy/deploy.sh deploy/tests/*.test.sh` 通过（等同 `deploy/project.yaml:45-48` 声明的 `shell-syntax` 静态检查命令）。`<!-- window -->`
- [x] 4.2 目标机跑 `bash deploy/tests/entry-contract.test.sh`：离线组全绿；依赖目标机的组按既有规则 SKIP 记数，不计 fail。实测 `pass=294 fail=0 skip=0`（目标机 101，运行树 ecd43a9b；merge master 后最终树 `4409ebe4…` 由 e2e 契约步复验绿）。`<!-- window -->`
- [x] 4.3 在 detached 隔离树上人核一次真实场景：`wait --job <句柄>` 报错出现提示 → 补 `--branch master` 后派生 ns 变为 `andops-master`。实测（目标机 101，detached `ecd43a9b`）：缺省报 `不在预期 ns andops-detached-ecd43a9b（…当前树为 detached（HEAD ecd43a9b）…请显式传 --branch…）`；补 `--branch master` 后报 `不在预期 ns andops-master（…核对 --branch 与提交分支一致）`。`<!-- window -->` `<!-- cross-domain -->`
- [x] 4.4 改动范围复核：`git status --short` 与 `git diff --stat` 仅含 `deploy/deploy.sh`、`deploy/README.md`、`deploy/tests/entry-contract.test.sh`；[禁止] 出现 `docs/architecture/system-model.md` 的契约表改动、`deploy/README.md:22-30` 动词表新增 `prune` 行、`norms/`、`skills/`、`dev-notes/` 的改动（契约表与 `prune` 行归同批 `sync-deploy-port-verbs`）。

## Workflow follow-up

- 与同批 `sync-deploy-port-verbs` 的交接：本 change 只改 `--help` / `usage` 帮助面与 `deploy/README.md` 的派生口径小节；该 change 追平 `deploy/README.md:22-30` 动词表的 `prune` 行与 `docs/architecture/system-model.md:131-133` 契约表，两 change 不改同一段落、不改同一张表。`<!-- cross-domain -->`
- 本 change 合入后，由收口流程（`and-feature-qualify` / `and-feature-admit`）回填迭代三件套并关闭台账 F-99；本 change 不改 `dev-notes/`。`<!-- cross-domain -->`
- 合并收口后归档本 change（`openspec archive`）。
