# Tasks

## 1. 口径统一

- [x] 1.1 `norms/core/AGENTS-project.md` §5.3 的 tag 形态句改为无前缀口径（与 `git tag -l` 实况一致）；验证：与 `compatibility.md` §7「现行名」列同词，不引入第三种写法
- [x] 1.2 `docs/architecture/compatibility.md` §7 载体列的 `v<…>` 改为无前缀；验证：同表两列同词，全表无 `v<主>` 形态残留

## 2. tag 命名守卫

- [x] 2.1 在 `skills/_shared/tests/` 增 tag 命名断言：仓库存在形如 `x.y.z` 的产品 tag 时校验其符合裁决口径，无此类 tag 时判 `skipped`（非 error）；验证：本仓三枚 tag `1.0.0` / `1.1.0` / `1.2.0` 通过；构造无 tag 夹具时 skipped
- [x] 2.2 复核断言不越界：不校验非 `x.y.z` 形态的 tag（如里程碑标记）；验证：构造 `milestone-x` 类 tag 不触发报红

## 3. F-111 判据脱管结论

- [x] 3.1 报告写结论与证据链：原对象 `docs/user-guide/windows-nginx-frontdoor.md` 已不存在 → 现址 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md` 页脚仍 `1.2.0` → `AGENTS-docs.md` §1.4 只约束 `docs/**`，迁出即脱管；验证：结论含三处实测、给出「以判据脱管关闭」的处置建议
- [x] 3.2 明确不动作项：不回改新址页脚、不重打 tag；验证：报告非目标节列明

## 4. 校验

- [x] 4.1 跑 `check_docs.py` + `check_norms.py`；验证：rc=0
- [x] 4.2 复核三枚既有 tag 未被本 change 触碰；验证：`git tag -l` 输出与改动前一致
