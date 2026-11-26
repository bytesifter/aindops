# Design

## Context

- `verb_prune`（`deploy/deploy.sh:1741`）候选唯一来源是 `PRUNE_CANDIDATES`（机器侧占用画像经环境注入）；本仓应用镜像清单为空 → 恒为空集 → `not_applicable`。
- `andops_tmp_root()`（`:269`）已定义 `~/.andops/tmp/andops`，但无枚举、无年龄门、无删除实现。
- `norms/core/reclaim-contract.md` 的可删性表已有「一次性域」行：终态且无认领行；`ns` 确认删除后整域连带（`sweep_orphans` / `gc_domain`）。
- 实测存量：`/root/.andops/tmp/` 5.4 MB / 23 项（9 个域目录，8 个 ≤ 2026-11-15；14 个调试件）。

## Goals / Non-Goals

**Goals:**

- tmp 面有枚举 + 年龄门 + dry-run 清单 + `--yes` 执行，报告可据此验收「下轮清单递减」。
- 旧语义（`prune` 缺省 = 镜像候选）完全不变。

**Non-Goals:**

- 不动镜像候选判据（§3.2 四步）与 digest 逻辑。
- 不删非空域目录、不删未过年龄门的件。
- 不改变 `test --collect` 路径的「用后即清」语义。

## Decisions

### D1 用 `--scope` 扩面，不新增动词

入口动词闭集（build / up / check / test / smoke / recycle / prune / wait）不增；`prune --scope images|tmp|all`，缺省 `images` → 旧调用零行为变化。备选（新增 `prune-tmp` 动词）会扩大入口契约面并让调用方多记一个动词。

### D2 年龄门进取值面，dry-run 必须显示年龄与大小

`norms/agents-defaults.yaml` 的 `deploy:` 段增 `tmp_reclaim_age_days`（缺键入口内置兜底）。dry-run 清单逐条列「路径 / 年龄 / 字节 / 归属域」；不过年龄门的件只列不删。理由：tmp 目录里既有历史残留也有当前运行产物，年龄是最便宜的可复核区分。

### D3 只删两类对象

「域目录（`~/.andops/tmp/andops/<域>`，空或只含已知一次性件）」与「根级一次性件（过年龄门）」。非空且含未知内容的域只列不删，避免把「正在跑的收证目录」当残留。

## Risks / Trade-offs

- [Risk] 误删当前运行的收证目录 → Mitigation：年龄门 + dry-run 人工确认 + `--yes` 二次开关；域目录非空时默认不删。
- [Risk] 目标机与执行机的 `~/.andops/tmp` 形态差异（Windows 本机无此路径）→ Mitigation：`tmp` 面在非目标机执行时记 `not_applicable`（与现有 `prune` 的「空集是事实」同构），不假装扫过。
- [Trade-off] 首次执行会一次删掉积压 23 项 → 先 `--dry-run` 交人看一眼，属预期流程。
