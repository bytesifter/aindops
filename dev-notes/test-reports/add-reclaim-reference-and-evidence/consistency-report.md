# change↔代码一致性核对报告：add-reclaim-reference-and-evidence

- **结论字段**：可复核 CRITICAL 数：**0**
- **档位（profile）**：delivery
- **核对时间**：2026-11-04
- **核对方式**：openspec 自带核对能力（`openspec-verify-change` 工作流，只读）；核对入参 = 前置门禁口径 change 列表（`skills/_shared/worktree_branch_changes.py` 于本步重取，source=branch，恰为 `add-reclaim-reference-and-evidence`）
- **边界声明**：本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3）输入

## Summary Scorecard

| 维度 | 状态 |
|------|------|
| Completeness | 14/14 任务完成；Spec Coverage Not applicable（`skip_specs: true`，无 delta spec） |
| Correctness | Not applicable（无 ADDED / MODIFIED 需求——本 change 为纯规范变更且 `skip_specs`） |
| Coherence | design 11 条决策全部落位；§3.2 为判据正文唯一权威，其余位置为指针 |

## CRITICAL

无。

## WARNING

无。

## SUGGESTION

无。

## 判定依据明细

| 检查 | 结论 | 依据 |
|------|------|------|
| Task Completion | 14/14 完成（apply instructions：total 14 / complete 14 / remaining 0；`worktree_merge_check.py --completeness-only` verdict=complete） | `openspec/changes/add-reclaim-reference-and-evidence/tasks.md` |
| Spec Coverage / 需求映射 / 场景覆盖 | Not applicable | `.openspec.yaml` 声明 `skip_specs: true`，specs 产物状态 skipped，无 delta spec 可核对 |
| 改动范围（纯规范变更） | 符合 | `git diff master...HEAD --name-only -- deploy skills cli` 计数 0；改动仅 `norms/AGENTS-deploy.md` + `openspec/changes/...` + `dev-notes/requirements/...` |
| Decision 1 digest 为单位 | 遵循 | `norms/AGENTS-deploy.md:124`「以 digest 为单位判定与报告；[禁止] 以『该 tag 无引用』作为删除依据」 |
| Decision 2 候选来源 = 运行态且先于删 ns | 遵循 | `norms/AGENTS-deploy.md:128`「取自被回收 `ns` 的运行态实际引用，且 [必须] 在删除 `ns` 之前读取」 |
| Decision 3 快照排除目标 ns | 遵循 | `norms/AGENTS-deploy.md:129`「[必须] 排除被回收 `ns` 自身——否则目标自己撑住自己，永不回收」 |
| Decision 4 快照失败全停 | 遵循 | `norms/AGENTS-deploy.md:129`「快照取不到 → **全停**……[禁止] 降级为『无引用』或『只删 `ns`』继续」 |
| Decision 5 引用集枚举规则入规范 | 遵循 | `norms/AGENTS-deploy.md:129`「[必须] 覆盖**所有会发起镜像拉取的工作负载声明**（[禁止] 以对象类型裁剪而漏掉 Job / CronJob 等一次性负载）」——规则在规范正文，非项目声明面 |
| Decision 6 保留集是 veto set + 候选显式指认 | 遵循 | `norms/AGENTS-deploy.md:137`「候选由调用方显式指认；[禁止] 入口自行枚举 registry 全集再减去保留集——保留集是**删除下限（veto set）**」 |
| Decision 7 保留集并上镜像清单全集 | 遵循 | `norms/AGENTS-deploy.md:138`「保留集 [必须] ⊇ 引用快照 ∪ **镜像清单全集**（构建 base + 运行期，与 `check` / `warm` 同源）」；术语边界见同节非目标②「buildkit 构建缓存（构建引擎本地层缓存）」与 `:88`「registry 内的构建基础镜像属应用制品」 |
| Decision 8 四态 + 失败非零退出，仍被引用为成功态 | 遵循 | `norms/AGENTS-deploy.md:131`「已回收 / 已不存在 / 仍被引用（合法成功态）/ 删除失败；前三态不判失败；存在『删除失败』→ 汇总后非零退出」 |
| Decision 9 不新增闸门 / 不新增声明面字段 | 遵循 | 全文无新增确认闸门表述；§四 `:155` 只登记「跨机共享 registry」为已命名缺口，未要求项目声明消费者范围（`git diff` 无 `deploy/` 声明面 schema 改动） |
| Decision 10 §二 不动 / §四 派生式不动 / 镜像身份不动 | 遵循 | `git diff -U0 master...HEAD` 的 hunk 范围为 `:85-88`、`:120-142`、`:155`、`:221`、`:294-295`；§二 分工表未命中，§四 派生式三对象与「镜像身份绑定 rev」未命中 |
| Decision 11 版本 3.9 → 4.0 | 遵循 | `norms/AGENTS-deploy.md:294-295`「最后更新 2026-11-04 / 版本 4.0」 |
| 主题单一权威（`AGENTS.md` §六.7） | 一致 | 「引用快照」规则正文仅在 §3.2 `:129`，`:138` / `:155` 为引用或缺口登记；「镜像清单全集」沿用 §三 既有概念（`:82` / `:87` / `:275`），未造第二定义 |
| 规范检查器 | 通过 | `check_norms.py .` errors 0 / warnings 0；`check_skill_contracts.py` 0 处命中 |

## 核对限度声明

本核对为 AI 语义核对，非穷尽证明；「无 finding」表示在核对口径内未发现偏差，不构成对规范内容在**下游实现**中落地的担保——本 change 刻意只改规范，`deploy/deploy.sh` 的 `verb_recycle` 现行为仍不合规（`|| true`、无快照、无四态），已登记为承接项与后续 change，见 `dev-notes/requirements/add-reclaim-reference-and-evidence/README.md`。

## 附：本步执行留痕

- 前置门禁与一致性核对共用脚本 `skills/_shared/worktree_branch_changes.py`；在 Windows 上其默认 `openspec` 解析失败（npm shim 指向不存在的 `bin/openspec.js`），表现为 `verdict: undecidable / total 0`。显式传 `--openspec "D:\Program Files\nodejs\openspec.cmd"` 后为 `verdict: complete`（14/14）。此为调用环境问题，非 change 问题。
