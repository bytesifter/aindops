# Design

## Context

- `verb_prune`（`deploy.sh:1840-1862`）已支持 `--dry-run` / `--yes` / `--scope images|tmp|all`；`_prune_tmp`（`:1792-1837`）是形态范本（年龄门 / dry-run 逐条 / yes 才删 / 非目标机空集 / 四态计数）。
- `_prune_images`（`:1864-1883`）是桩：候选来自 `PRUNE_CANDIDATES` 环境变量，`--yes` 时输出「未执行——候选判据待补」。
- 删除能力已存在于 `recycle` 段：`DELETE /v2/<repo>/manifests/<digest>`（`:2115`）+ 事后复验 `GET manifests/<digest>`（`:2120`）；tag→digest 解析由 `_recycle_image_digest`（`:1758-1778`）提供，rc 语义已定义（`0` 解析成功 / `8` 死引用 / `9` 非本 registry / `1` 解析失败）。
- 引用快照采集由 `_recycle_collect_into`（`:1747-1756`）承担，覆盖 deploy / sts / ds / rs / job / cronjob / pod 全类型（§3.2 第 2 步「[禁止] 以对象类型裁剪」）。
- 本仓 `deploy/project.yaml` 无镜像清单声明键（零工作负载），故镜像清单全集 = 空集——这是**事实**，不是未观测。
- 规范 §3.2 的 `prune` 三条已成文（`:154-158`），动机与缺口见 proposal.md「Why」。

## Goals / Non-Goals

**Goals**：`prune` 镜像面产出真实四态；候选与保留集都来自显式声明；本仓空清单如实记 `not_applicable`。

**Non-Goals**：不改 `recycle` 的四步判据与运行态防护；不在本 change 引入「镜像清单」的项目声明键（§三 权威尚未定义键名与形状，属另一 change）；不做 buildkit 缓存（机器域，§3.2 非目标）。

## Decisions

### D1 候选通道：命令行显式参数为主，环境变量降为兼容

新增 `--candidate <ref>`（可重复）与 `--candidates-file <path>`（每行一个 ref，忽略空行与 `#` 注释）；`PRUNE_CANDIDATES` 保留但只在两者均缺省时生效。

- 理由：§3.2 :156 要求「候选由调用方显式指认」并把确认留痕；命令行参数会原样进报告命令，环境变量不会。
- 备选：只保留环境变量 —— 否决：调用形态不可复核，且 tidy 跨树驱动时环境变量极易泄漏到其他动词。

### D2 保留集三段取并集

保留集 = ① 引用快照（复用 `_recycle_collect_into`，排除候选自身）∪ ② 镜像清单全集 ∪ ③ `--keep <ref>`（可重复）。

- ② 本仓为空；实现上做成「来源函数 + 空集退化」，并在报告里明示「镜像清单来源：空集」——[禁止] 把「空集」与「未读取」混为一谈。
- 理由：§3.2 :157 明确保留集是**删除下限（veto set）**，不是回收清单；三段缺一都会让构建期消费者被误删。

### D3 判定单位是 digest，删除后必须复验

候选 ref → `_recycle_image_digest` 解析为 digest；veto 命中按 digest 比对；删除以 digest 为单位调 `DELETE manifests/<digest>`，随后 `GET` 复验消失。

- 理由：§3.2 :141 / :158（删除判定与报告单位是 digest；四态同 `recycle` 第 4 步）；tag 与 digest 多对一时按 tag 判定会误删同名多 tag。
- 解析 rc ≠ 0 的处理：`8`（死引用）→ 记「已不存在」（幂等命中语义）；`9`（非本 registry）→ 记「判据不可得」不删；`1`（解析失败）→ 记「删除失败」并置非零。

### D4 四态与退出码

逐项报 **已回收** / **已不存在** / **仍被引用**（注明 veto 来源：引用快照 / 清单 / `--keep`）/ **删除失败**；前三态不判失败，存在删除失败 → 汇总非零退出（§3.2 :148）。

### D5 空集与判据不可得分流

候选空集 → `not_applicable`（本仓事实）；快照取不到 → 候选全部记「判据不可得」并 `不应删`，但仍入四态账（保留回收索引），[禁止] 降级为「无引用」删除（§3.2 :146）。

## Risks / Trade-offs

- [Risk] ② 镜像清单全集在本仓无声明源 → 下游项目若照此实现，构建期消费者可能不在 veto 集内 → 缓解：报告强制明示「清单来源」，并把「项目镜像清单声明键缺失」作为实施发现交 master 侧登记（不在本 change 造键）。
- [Risk] 删除不可逆（registry manifest 删除连带所有指向该 digest 的 tag）→ 缓解：默认 `--dry-run` 输出候选与 veto 明细；`--yes` 才执行；候选只能显式给（入口不自行枚举 registry 全集）。
- [Trade-off] 保留 `PRUNE_CANDIDATES` 兼容通道使「谁是权威输入」需在文档与 usage 里写清顺序 → 接受：先命令行为主、env 为兼容，写进 §3.2 段。

## Migration Plan

1. 用例先行：候选三通道优先级 / veto 三段 / digest 解析三态（8、9、1）/ 四态计数与退出码 / 空集 `not_applicable`；
2. 实现：入参面 → 保留集 → 判定与删除 → 四态；
3. 规范：§3.2 `prune` 段补入参形态；`governance-standards.md` 补四态记账形态；
4. 集成：契约用例全绿；本仓跑 `prune --scope images` 应稳定输出 `not_applicable`（空清单事实）；目标机对真实 registry 跑一次 `--dry-run`，结果入验证报告。
