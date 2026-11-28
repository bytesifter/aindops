# 迭代需求：align-declaration-surface

- 分支：feature/align-declaration-surface
- 批次：2026.11.27

## 需求清单

- R-1 docs 默认布局权威（`norms/agents-defaults.yaml` 的 `layout.docs`）[必须] 含 `reference/`，且行集与 `norms/core/AGENTS-docs.md` §1.2 层 2 枚举一致
- R-2 项目 context（`openspec/config.yaml`）的「参照系」行 [必须] 列出本仓实际 docs 落点（含 `technical/`、`concepts/`、`reference/contracts/`），且不复述 §1.2 的必建 / 条件必建规则
- R-3 规范体系内 [禁止] 残留旧迭代身份恒等式「worktree = 分支 = feature」；迭代身份口径唯一为 `AGENTS-docs.md` §1.8 声明制
- R-4 受管面（`norms/` `skills/` `cli/` `deploy/` `docs/` `articles/` `scripts/`）[禁止] 带 UTF-8 BOM（首 3 字节 `EF BB BF`），且该判据接入准出门禁
- R-5 分发面既有 BOM 两件 [必须] 清洗，且文件内容（除首字节）不变

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-4 | P0 | 守卫缺口是本次事故类根因（2026-11-27 两次现场复现：事件 JSON 被拒读、管道解码失败）；不接门禁则工具空转（F-179 先例） |
| R-1 | P1 | 声明面与规范正文不一致会让下游按默认布局漏建目录；成本低、影响面跨项目 |
| R-3 | P1 | 同一文件内自相矛盾（:130 vs :144）持续误导新迭代写法；F-153 登记 |
| R-5 | P1 | 残余在分发明面随 `and update` 扩散；清洗成本极低（内容不变） |
| R-2 | P1 | context 滞后使 AI 取落点回落旧三目录；与 R-1 同一主题的声明面 |

## 判据摘要

- R-1：`layout.docs` 行集与 §1.2 层 2 枚举 10 项逐项比对，缺集与多集均为空
- R-2：`openspec context --json` 返回 `root.path` 非空；`context` 段含 `technical/`、`concepts/`、`reference/contracts/`；全文零命中「必建」「条件必建」
- R-3：`norms/` 与 `openspec/` 检索「worktree = 分支」零命中；`AGENTS-docs.md` 同文件内无相反表述；`dev-notes/` 存量按 §1.8 不回改
- R-4：`python skills/_shared/tests/check_bom_free.py <仓库根>` rc=0；`verify-standards.md` §三 门禁表含第 14 门；夹具用例三态（带 BOM 红 / 干净绿 / 非受管面忽略）通过
- R-5：两文件首 3 字节非 `EF BB BF`；`git diff` 对两文件仅首行差异

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 下游项目（经 `and update` 分发） | 默认 docs 布局新增 `reference/` 目录 | 否 | 无（随分发自动生效） |
| 下游项目（经 `and update` 分发） | 新增 BOM 守卫脚本与准出门禁第 14 门 | 否 | 无（随分发自动生效） |

**最后更新**：2026-11-27
**版本**：0.1
