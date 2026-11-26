# Tasks

## 1. 契约判据

- [x] 1.1 `norms/core/evidence-contract.md` §四 增 `EV_ROOT` 三判据（绝对路径 / 字符形态 / 落点范围）与「非法即拒跑、回显原值」；`EV_LATEST` 限 `.` 或单段。验收：`check_norms.py` 0 error；`check_core_snapshot.py` OK（快照已重生成）。

## 2. 入口断言

- [x] 2.1 `deploy/deploy.sh` `evidence_root()` 在写盘前做三判据（`_assert_ev_root` / `_assert_ev_latest`），失败 `die` 并回显原值。验收：实测三形态均拒跑且不建目录——全角冒号（`D：codeandops…`）→「含全角冒号」、相对路径（`relative/x`）→「不是绝对路径」、反斜杠（`C:\code\x`）→「含反斜杠」。
- [x] 2.2 `test` 动词在 `mkdir -p` 后对最终路径做形态回查；失败清理空目录并 `die`。验收：代码路径已实现；`bash -n` 通过；合法路径实测可创建并继续到后续步骤（本地止于 kubectl 缺失，属环境缺口非本断言）。

## 3. 测试

- [x] 3.1 `deploy/tests/entry-contract.test.sh` 增组 (19)「EV_ROOT 合法性」12 条断言：全角冒号 / 相对 / 反斜杠 / 点相对 / 仓库内绝对放行 / `EV_LATEST` 含分隔符 / `.` 放行 / 临时根放行 / 含空格放行 + 入口拒跑 / 未建目录 / 报因点名。验收：`bash -n` 通过；组 (19) 以等价最小 harness 隔离实跑 **pass=12 fail=0**（整套件长跑归准出 T2 证据）。
- [x] 3.2 合法路径含空格（形如 `/tmp/andops-ev 2`）用例必须通过。验收：组 (19-h2) 断言 rc=0（实测直测 `_assert_ev_root "/tmp/andops-ev 2"` → rc=0）。

## 4. 文档

- [x] 4.1 `deploy/README.md` 增「证据根约束」一段（绝对路径 / 禁全角冒号与反斜杠 / 落点限仓库根、`~/.andops`、执行机临时根；判据指 `norms/core/evidence-contract.md` §四）。验收：grep 命中，且不与契约正文重复（只写结论 + 指针）。

## 5. 集成

- [x] 5.1 本迭代以显式 `EV_ROOT` 跑一次 `test --layer`：本地执行到 `kubectl` 缺失即停（环境缺口）；真机分层执行归准出阶段的 `and-feature-qualify`（test-plan 表态 covered）。验收：本地阶段输出不含任何 EV_ROOT 判据报错。

## Workflow follow-up

- 准出阶段在目标机 101 上以显式 `EV_ROOT` 跑分层测试，确认新断言不改变正常落点；若 101 不可达，按 `not_executed` 记。
