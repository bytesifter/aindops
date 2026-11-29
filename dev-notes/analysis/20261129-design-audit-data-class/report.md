# 设计文档体系复跑：位置 / 结构关（数据类闭合）

## 入口指纹

- branch：`feature/converge-article-docs`
- worktree：`D:\code\andops\.agents\worktrees\converge-article-docs`
- host：`LAPTOP-54A5IK37`
- session：`session-de986dfc-1ff6-47b9-9df5-5b62b61dbbce`

## 作用范围

- 只读复跑 `and-design-audit` 的**位置关 + 结构关**，对象 = `docs/architecture/`（架构文档类型）；内容关不在本任务范围。
- 判定标准运行时抽取自 `norms/core/AGENTS-docs.md` §1.2（架构文档类型枚举与落点）与 §1.4（格式要点）。

## 抽取的文档模型（带规范依据）

| 类型 | 落点 | 必备性 | 规范依据 |
|---|---|---|---|
| 业务 | `docs/architecture/` | 必备 | `AGENTS-docs.md` §1.2 架构枚举 |
| 应用 | `docs/architecture/` | 必备 | 同上 |
| 部署 | `docs/architecture/` | 必备 | 同上 |
| 数据 | `docs/architecture/` | 必备 | 同上 |
| 技术 | `docs/architecture/` | 必备 | 同上 |
| 安全 / 集成与开放 | `docs/architecture/` | 可选 | 同上 |

结构要求：定位 / 读者 / 不覆盖 + 类型元数据 + 页脚 `最后更新` / `版本` + 相对链接可达（`AGENTS-docs.md` §1.4、`docs/README.md` 元数据条）。

## 判定

| 关 | 文档 | 判断 | 规范依据 | 现状 | 修改方向 |
|---|---|---|---|---|---|
| 位置 | 业务 / 应用 | 通过 | §1.2 | `system-model.md` 覆盖五环 / 对象 / 权限 / 接口 | 无 |
| 位置 | 部署 | 通过 | §1.2 | `deployment.md` 在位 | 无 |
| 位置 | **数据** | **通过（原命中已消解）** | §1.2 | 新增 `docs/architecture/data-model.md`：台账 / 证据 / 声明三数据面、存储（git，无 DB）、流转、失效面 | 无 |
| 位置 | 技术 | 通过 | §1.2 | `technology.md` 在位 | 无 |
| 结构 | `data-model.md` | 通过 | §1.4 / docs README 元数据条 | 含定位 / 读者 / 不覆盖；页脚 `最后更新 2026-11-29` / `版本 1.3.0`；相对链接全部可达；`check_docs.py` rc=0 | 无 |

## 结论

- 原审计 F-3「`docs/architecture/` 缺『数据』类文档」**不再命中**；位置关、结构关均绿。
- 文件名为 `data-model.md` 而非 `data.md`：`check_docs.py` 的旧 taxonomy 黑名单（2.x 残留）显式禁止 `data.md`；新名同时满足 §1.2 数据类要求与旧名守卫。
- 枚举归属已在 `docs/reference/objects.md` 注记：数据是架构文档视图，不是第六类对象。

**最后更新**：2026-11-29
**版本**：0.1
