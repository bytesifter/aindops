# Proposal

## Why

产品 tag 命名与规范文本、与兼容表三方不一致：`norms/core/AGENTS-project.md` §5.3 要求打 `v<主>.<次>.<补>`，实际 `git tag -l` 为无前缀的 `1.0.0` / `1.1.0` / `1.2.0`（annotated）；`docs/architecture/compatibility.md` §7 同一张表内「载体列写 `v<…>`」（`:101`）与「历史映射现行名写 `1.0.0…`」（`:115-117`）自相矛盾。且 `skills/_shared/tests/*.py` 对 tag 命名**零校验**（实测 0 处），所以改完文本下次手工打 tag 仍会漂。台账 F-111（`docs/user-guide/windows-nginx-frontdoor.md` 页脚错标 `1.2.0`）与本条同源登记，但该文件已被上一轮迁至 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md`——`AGENTS-docs.md` §1.4 只约束 `docs/**` 页脚，迁出即**脱离该判据管辖**，需在本 change 记录该结论而非硬修。

## What Changes

- **口径裁决（design 留裁决与理由）**：①规范改无前缀（跟现状，零迁移）或 ②发布补 `v` 前缀（跟规范，需处置三枚既有 tag 的分叉）。
- `docs/architecture/compatibility.md` §7 同表统一为裁决口径（载体列与历史映射列同词）。
- 增 **tag 命名守卫**：有 tag 时校验命名符合 §5.3 裁决口径，不符即报；**无 tag 的项目跳过**（防 F-146 式下游假红）。
- **F-111 结论落档**：原对象已迁出 `docs/**`、判据脱管；本 change 只记结论与证据（实测 `docs/user-guide/windows-nginx-frontdoor.md` 不存在、新址 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md` 页脚仍 `1.2.0`），台账关闭动作交 master 侧。

## Capabilities

（无——命名口径与兼容表统一；`skip_specs: true`，依据 `AGENTS.md` §六.9）

## Impact

- **规范**：`norms/core/AGENTS-project.md` §5.3（口径措辞）。
- **文档**：`docs/architecture/compatibility.md` §7（同表统一）；`dev-notes/host/windows-frontdoor/frontdoor-nginx.md`（只记结论，若裁决要求则不动）。
- **守卫**：`skills/_shared/tests/`（新增 tag 命名断言，无 tag 即跳过）。
- **存量**：三枚既有 tag `1.0.0` / `1.1.0` / `1.2.0`（不重打、不改写——不可逆对象按既有历史保留）。

## 触碰路径

```
norms/core/AGENTS-project.md
docs/architecture/compatibility.md
skills/_shared/tests/check_docs.py
dev-notes/host/windows-frontdoor/frontdoor-nginx.md
```
