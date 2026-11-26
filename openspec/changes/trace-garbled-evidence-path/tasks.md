# Tasks

## 1. 契约判据

- [ ] 1.1 `norms/core/evidence-contract.md` §四/§五 增 `EV_ROOT` 三判据（绝对路径 / 字符形态 / 落点范围）与「非法即拒跑、回显原值」。验收：`check_norms.py` 0 error，且判据只写规则、不写 shell 细节。

## 2. 入口断言

- [ ] 2.1 `deploy/deploy.sh` `evidence_root()` 在任何 `mkdir` 之前做三判据，失败 `die` 并回显原值。验收：`EV_ROOT="D：codeandops…"`、`EV_ROOT=相对路径`、`EV_ROOT` 含反斜杠三形态均拒跑（rc≠0）且不产生任何目录。
- [ ] 2.2 `test` 动词在 `mkdir -p` 后对最终路径做一次形态与范围回查；回查失败清理本次新建的空目录并 `die`。验收：构造一个「拼接后越界」的路径，确认入口清理空目录后退出。

## 3. 测试

- [ ] 3.1 `deploy/tests/entry-contract.test.sh` 增非法 `EV_ROOT` 用例（全角冒号 / 无分隔符整段路径 / 相对路径）三条 + 合法用例一条。验收：`bash deploy/tests/entry-contract.test.sh` 全绿，非法三条均断言 rc≠0 且落点目录不存在。
- [ ] 3.2 合法路径含空格（形如 `20261114-092523 2`）的用例必须通过。验收：该用例断言目录按原样创建、路径可读。

## 4. 文档

- [ ] 4.1 `deploy/README.md` 的 test 动词条目补一句「`EV_ROOT` 必须绝对路径」。验收：grep 命中，且不与 `norms/core/evidence-contract.md` 判据正文重复（只引 §锚）。

## 5. 集成

- [ ] 5.1 本迭代自身跑一次 `test --layer`（带显式 `EV_ROOT`），确认正常路径不受新断言影响。验收：证据落点与既有形态一致（`dev-notes/feature/<迭代>/test-reports/latest/`）。

## Workflow follow-up

- 目标机与本地各跑一次显式 `EV_ROOT` 的 test 调用（串一个正常值），确认跨平台路径形态都通过判据。
