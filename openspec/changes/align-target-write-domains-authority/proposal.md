# Proposal

## Why

「目标机写操作三域分工」（git 归 skill / runtime 归入口 / 机器供给归 `and-machine-provision`）存在两份正文：`skills/_shared/references/safety-redlines.md:47-49` 与 `norms/flow/AGENTS-deploy.md:56-60`。前者复述分工并声明「接口、动词与就绪判定的单一权威见 `AGENTS-deploy.md`」，后者是部署域正文并声明自己是唯一权威——两份各自声明权威且互相指回，构成循环指针与双正文（`AGENTS.md` §六.7 冲突）。

## What Changes

- `safety-redlines.md` §二 只保留**红线句**：跨域只读、[禁止] 机器域生产 / 选择性删除应用制品、[禁止] 跨域传递写指令；删除三域分工的复述，改为指针 `norms/flow/AGENTS-deploy.md` §四。
- `norms/flow/AGENTS-deploy.md` §二（§2.2 写权域）为三域分工的**唯一正文**；补一句「安全地板的红线约束见 `skills/_shared/references/safety-redlines.md` §二」。
- 两份文件各自的「唯一权威」声明只留一处（部署域正文归 `AGENTS-deploy.md`；安全地板归 `safety-redlines.md`），[禁止] 互相复述。

## Capabilities

本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9）；本 change 属规则正文归属收敛，置 `skip_specs: true`。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

- `skills/_shared/references/safety-redlines.md` §二
- `norms/flow/AGENTS-deploy.md` §四

注：本 change 在迭代内先于 `align-norm-tiers` 执行；若 `align-norm-tiers` 已先把安全地板迁入 `norms/core/`，则本 change 的编辑对象以迁移后路径为准，正文归属结论不变。

## 触碰路径

```text
skills/_shared/references/safety-redlines.md
norms/flow/AGENTS-deploy.md
```
