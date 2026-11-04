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

## 前置门禁留痕（verify-standards §二）

| 门禁 | 判定 | 依据 |
|------|------|------|
| 执行入口（非 master 会话 worktree） | 放行 | 当前分支 `feature/add-reclaim-reference-and-evidence`，非 master |
| 改动存在 | 通过 | 相对 master 6 文件（`norms/AGENTS-deploy.md` + 4 个 change 产物 + 1 需求 README） |
| change 完整性三态 | **complete** | `worktree_branch_changes.py` → `complete`；`worktree_merge_check.py --completeness-only` → 14/14，0 待办 |
| 本地镜像同步（本轮改 `skills/` 时） | **不适用（本轮未改 `skills/`）** | `git diff master...HEAD --name-only -- skills` 计数 0；§二 亦未触碰 |

**脚本调用的环境注意**：前置门禁与一致性核对共用 `skills/_shared/worktree_branch_changes.py`；在 Windows 上其默认 `openspec` 解析失败（npm shim 指向不存在的 `bin/openspec.js`），表现为 `verdict: undecidable / total 0`。显式传 `--openspec "D:\Program Files\nodejs\openspec.cmd"` 后为 `verdict: complete`（14/14）。此为调用环境问题，非 change 问题；`worktree_merge_check.py --completeness-only` 不受影响。

## 步骤结局留痕（三态）

| 步骤 | 结局 | 记录 |
|------|------|------|
| 固化（提交本轮改动） | 不适用 | 无未提交改动（实施已在 `1b1cb80` 提交） |
| 同步主干（merge master） | 执行 | `Already up to date`，无冲突 |
| change↔代码一致性核对 | 执行 | 本报告，可复核 CRITICAL 数 0 |
| 推送（先推后拉） | 执行 | `origin/feature/add-reclaim-reference-and-evidence`（`1b1cb80`） |
| 目标机检出 | 执行 | 目标机 base clone 缺 fetch refspec，补 `remote.origin.fetch` 后 fetch；worktree `~/.andops/worktrees/andops/add-reclaim-reference-and-evidence` |
| ensure-ready | 执行 | `check --json` → `{"overall":"pass"}` |
| unit | 执行 | andops 175/175 pass；cli 100 例（98 pass / 2 platform skip） |
| 构建 / 部署 | 执行 | `build` 零清单幂等成功；`up` 幂等建 ns `andops-feature-add-reclaim-reference-and-evidence` |
| 预热（`warm`） | 不适用 | 入口未暴露 `warm`（`usage` 无该动词） |
| systest | 执行 | andops 17/17 pass |
| e2e | 执行 | 全动词演练 + 入口契约校验 pass |
| 证据归档 | 执行 | 4 份义务证据（2 unit + 1 systest + 1 e2e），指纹 `1e5d9712da6d` |
