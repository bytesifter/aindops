# 规范四层模型收口断言汇总（change align-norm-four-layers）

> 类型：收口断言报告（任务 6.4）
> 判据：`openspec/changes/align-norm-four-layers/tasks.md` 任务 6.4（五项计数归零 + 全套 checker 绿）

## 断言结果

| # | 断言 | 目标 | 实测 | 判定 |
|---|---|---|---|---|
| 1 | 归属冲突归零 | 契约 §一 与 §二 不再双清单 | 契约 §一 改指针（v3.0），四层唯一表在 `AGENTS.md` §二；两份清单对撞 6 份文件的根因消除 | 绿 |
| 2 | 跨层断链归零 | 17 处悬空引用修复 | 扫描（旧 `./AGENTS-X.md` 兄弟形态 + 新旧混拼）0 处不可达；`check_norms` 引用检查 errors=0 | 绿 |
| 3 | 旧层名归零 | 触发层 / 横切层 / 程序项目层 / 文档项目层 / 默认值层 / business 约定 | norms + docs 活跃面 0 命中（历史 `dev-notes/`、`openspec/changes/archive/`、退役名释义除外） | 绿 |
| 4 | 缺元数据归零 | 每份规范「最后更新 / 版本 / 类型」齐备 | `check_norms` norm-metadata + norm-type-metadata errors=0（含补齐 `classify-contract` / `gate-contract`） | 绿 |
| 5 | 幽灵脚本归零 | `check_business_norms.py` 引用清零 | 全仓 0 命中；契约 §五 校验表改为真实存在的三个检查器 | 绿 |

## 检查器终态（任务 6.1）

| 检查器 | 退出码 |
|---|---|
| `check_norms.py` | 0（errors=0，warnings=11 为既有 advisory 清单） |
| `check_norm_map.py`（新增） | 0（成员 48 件 ↔ §二 ↔ 地图三方一致） |
| `check_core_snapshot.py` | 0（快照 19 件重生成后对拍一致） |
| `check_skill_contracts.py` | 0 |
| `check_docs.py` | 0 |
| `check_skill_copy_sync.py` | 0（`.dsh` 镜像同步后） |
| `pytest skills/_shared/tests` | 692 passed（含修正的 5 个旧布局 fixture） |
| `openspec validate align-norm-four-layers` | 0（skip_specs 生效） |

## 迁移演练（任务 6.3）

夹具项目（旧布局：`norms/defaults/` + `norms/business/` + `.andops-norms.json`）经 `planNormMigration` / `applyNormMigration`：

- 已改动副本（`AGENTS-feishu.md`）→ 移入 `norms/project/`（内容零改动）；
- 未改动副本 → 删除；基线文件 → 删除；
- 二次计划 actionable = 0（幂等）；CLI 单测夹具同口径全绿。

## 残余（不阻断，已登记 norm-map §5）

1. team 层跨机 / 无源仓无快照降级（报告记 `N/A（无源仓，team 不可读）`）；
2. flow「可调整与扩充」的机制（扩展点 + skill 读取面）未实现，本批只改定义。

**最后更新**：2026-11-26
