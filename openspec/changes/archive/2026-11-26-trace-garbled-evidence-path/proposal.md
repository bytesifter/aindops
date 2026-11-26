# Proposal

## Why

2026-11-16 实测：某工作树内出现 18 件证据文件名形如 `D：codeandopsdev-notesgovernance20261114-092523 2/runs/...`——整段 Windows 路径被当成**单个相对目录名**落盘（分隔符丢失、冒号变全角），既不是可读目录也不可复算；同类乱码目录在目标机样本亦出现。

根因在入口：`deploy/deploy.sh` 的 `evidence_root()` 对显式 `EV_ROOT` / `EV_LATEST` **原样透传**（`:415-417` 直接 `printf`，零校验），随后 `:1330` 用 `${EV_ROOT}/runs/...` 直接 `mkdir -p`。只要传入值不是合法绝对路径，它就会被当作相对路径在当前树里造目录。落点契约 `norms/core/evidence-contract.md` §四 也只在表格里写「显式 `EV_ROOT` 指定的临时面」，**没有合法性判据**。

## What Changes

- `norms/core/evidence-contract.md` §四/§五 增 `EV_ROOT` 合法性三判据：① 必须是绝对路径（`/` 或 `X:/` 起头）；② [禁止] 含全角冒号 / 反斜杠 / 空白目录段；③ 解析后必须落在仓库内或声明面允许的外置根内。任一不满足 → 入口拒跑并回显原值。
- `deploy/deploy.sh`：`evidence_root()` 增上述断言（fail-closed，不发明目录）；`test` 动词在 `mkdir -p` 前后各做一次形态回查（创建前断言、创建后校验路径仍合法），非法即 `die` 并清理本次新建的空目录。
- `deploy/tests/entry-contract.test.sh` 增三类非法 `EV_ROOT` 用例（全角冒号、无分隔符整段路径、相对路径），断言全部拒跑；合法用例保持通过。
- 契约测试与入口注释同步（`deploy/README.md` 的 test 动词条目补一句「`EV_ROOT` 必须绝对路径」）。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9）；本 change 改证据落点契约判据与入口断言，无 spec 级行为声明。`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 契约：`norms/core/evidence-contract.md`（§四/§五 判据）。
- 入口：`deploy/deploy.sh`（`evidence_root()` 断言 + `test` 动词落点回查）。
- 测试：`deploy/tests/entry-contract.test.sh`（非法 `EV_ROOT` 用例）。
- 文档：`deploy/README.md`（`EV_ROOT` 约束一句）。
- 不改变正常路径的落点（迭代内 / master 集成 / 显式沙箱三形态不变）。

## 触碰路径

```text
norms/core/evidence-contract.md
deploy/deploy.sh
deploy/tests/entry-contract.test.sh
deploy/README.md
```
