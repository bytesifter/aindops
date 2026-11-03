# Design

## Context

见 `proposal.md` — Why。设计上需要约束的现状：

- 该 skill `distribute: false`，目标项目拿不到 skill 与命令（`cli/src/opencode.ts` 的 `listExpectedSkillsFor` 对非本仓目标只返回可分发 skill，命令面同源），因此改名**不存在下游兼容窗口**。
- 产物已有真实历史：`dev-notes/host/LAPTOP-54A5IK37/ledger.jsonl`（31 KB，16 次运行）、`suggestions.json`、16 份 Markdown 报告，全部按 `dev-notes/host/<hostname>/` 落盘。
- 守卫分工：`check_skill_contracts.py` 管四面一致性（I1）、旧名（I2）、模态（I4）、章节（I6）、frontmatter（I7）；`retired-names.yaml` 的扫描面是 `AGENTS.md / README.md / norms/ / docs/ / skills/ / cli/README.md`，**不含 `openspec/specs/`**。
- `openspec/specs/and-host-govern/spec.md`（25 条 requirement）是误建产物，§六.9 与 config context 都写明「不设 specs / 禁止重建能力 spec 目录」。

## Goals / Non-Goals

**Goals:**

- 四面改名一次到位，不留第三态（目录已改、name 未改这类）。
- 产物 schema 迁移后，历史账本与建议箱仍可读，且能识别出「这是旧 schema 行」。
- `localenv` 成为命名体系里**有判据的**先例，而不是一次豁免。

**Non-Goals:**

- 不改动任何清理/迁移行为（归 `add-localenv-app-reclaim`）。
- 不迁移、不改写 `dev-notes/host/**` 历史证据。
- 不为 `.opencode/andops.yaml` 的旧声明键做长期兼容层。

## Decisions

### D1 对象词取 `localenv`，不取 `env` / `devenv` / `host` / `workstation`

| 候选 | 否决理由 |
|---|---|
| `env` | 与 `and-env-ready` / `and-env-tidy` 形成近义对（治理 vs 收敛），且这三个当前的隐式作用域都是「项目」，突然出现一个「本机」会破坏族内一致性 |
| `devenv` | 行业既有词，但语义把**远程测试机**也圈进「开发环境」，与 `and-machine-manage` 重叠 |
| `host` | 现状。问题即本 change 的动机：读作「主机磁盘」，且与 machine 撞词 |
| `workstation` | 准确但是硬件词，且不进 `env` 族，读不出「本机环境 ⊃ 项目环境」的包含关系 |
| `localenv` | **采纳**。`local` 是这个 skill 真正的区分轴（本机 / 远程机器 / 项目工作树），`env` 与 `and-env-*` 同族同义 |

### D2 产物 schema 双向兼容，而非「保持旧标识」或「一刀切迁移」

三选一里选了第三条：

- ~~保持 `and-host-govern/*` 不变~~：名字变了、产物标识没变，半年后无人能解释，且 schema 里嵌一个退役名本身就是 rot。
- ~~只认新标识~~：`ledger.jsonl` 的 16 行与 16 份历史报告里的 schema 字段会全部失读，历史治理链断掉。
- **采纳**：写入一律用 `and-localenv-govern/*`；读取侧对 `and-host-govern/*` 同等接受，并在产物中把旧行标注为 legacy（不改变其内容、不回写）。

判据：schema 是**读取契约**不是**命名装饰**——重命名可以，但必须保证读得回历史。

### D3 声明面旧键：报 warning，不静默、不兼容

`.opencode/andops.yaml` 从 `skills.and-host-govern.*` 改为 `skills.and-localenv-govern.*`。

- ~~兼容旧键~~：等于在一个「仅本仓、单实例」的配置上引入永久双写，收益为零。
- ~~静默忽略旧键~~：最坏结果——用户以为年龄门还是 45 天，实际走了兜底默认值，无人察觉。
- **采纳**：`config.ps1` 解析到未识别的 `skills.and-host-govern` 段时，向产物 `warnings` 追加一条「检测到已退役声明键，请迁移至 `skills.and-localenv-govern`」。这与该文件既有的「未声明 → 降级 + 提示」行为同构。

### D4 `openspec/specs/and-host-govern/` 退役，不随改名迁移

沿用 `2026-10-25-remove-specs` 定下的程序：**先核对内容归属，再删除**。

- 逐条核对 25 条 requirement 是否已被 `skills/and-localenv-govern/references/cleanup-standards.md`（清理语义、机制闭集、deny-list、产物契约）与 `migration-standards.md`（迁移三段式、回滚责任）承载。
- 有缺口 → 先补进 `references/`，再删目录。
- 不采用「改名成 `and-localenv-govern/spec.md`」：那会让 §六.9 的回归从 1 个变成 1 个更正式的形式。

### D5 历史证据原地不动

`dev-notes/host/<hostname>/` 目录名、历史 Markdown 报告内文一律不回改。理由：它们是**已发生事实的记录**，不是活跃文档；回改等于伪造历史，且会让 `retired-names` 的「历史教训」类别失去锚点。

### D6 复合对象判据写成「形态约束」，不写成「允许清单」

在 `AGENTS-skill.md` §二 现有那条之后补：

```
[必须] 复合对象仅在「限定词 + 对象」构成稳定术语、且无单字上位词时使用；
       形态为无连字符两段连写（如 `localenv`），[禁止] 三段以上、[禁止] 以复合对象规避分层设计。
```

写成形态约束而非白名单，是因为白名单会随 skill 数量膨胀；形态约束能拦住 `and-projectenv-*` / `and-remoteenv-*` 这类复制。

## Risks / Trade-offs

| 风险 | 缓解 |
|---|---|
| 四处改名漏一处 → 出现「目录已改、name 未改」的第三态 | 改名后本地先跑 `check_skill_contracts.py`（I1 四面 + I2 旧名），再在主工作树跑 `and update` 再生副本与命令面；feature worktree 内用 `check_skill_copy_sync.py` 兜住镜像一致性 |
| 读取侧双向兼容写出新的分叉（有人开始在两套标识间来回切） | 标准里写明「写入只允许新标识」，旧标识只读；`artifacts.test.ps1` 增断言：写入路径产出新 schema |
| 声明面键改名导致本机配置静默降级 | D3 的 warning 落进产物；本次改动同时在 SKILL.md 的解析链说明里点明新键 |
| 退役 spec 时把未承载的 requirement 一起删掉 | 任务里设为「逐条核对 → 缺口先补 references → 再删」，且删除前在 tasks 里勾选核对完成 |
| `localenv` 被后来者当作豁免模板 | D6 的判据 + `retired-names` 与守卫不放松；判据本身写进规范，评审时有依据说「不」 |

## Migration Plan

1. **改名前置**：确认 `add-localenv-app-reclaim` 尚未合入（它会新增 `app` 域，与本 change 只改名的范围互不阻塞，但同时改同一批文件会产生冲突；顺序上本 change 先合）。
2. **改名**：目录 → `SKILL.md` 的 `name`/标题/首段 → schema 字面量 → `@component` 注释 → 测试断言。
3. **再生装配面**：`and update`（本仓，**仅主工作树**）→ `.opencode/skills/`、`.opencode/commands/`、`.andops-manifest.json`。feature worktree 内该命令被 CLI 拒绝（linked worktree 不是安装目标），故本轮改由 `python skills/_shared/local_copy_sync.py` 镜像 + 按 `cli/templates/command.md` 渲染命令 + 手工改 manifest 落地，merge 后由主工作树 `and update` 权威再生并复跑 `check_skill_copy_sync.py`。
4. **手工改声明键**：`.opencode/andops.yaml`。
5. **规范与文档**：`AGENTS-skill.md` §二、`retired-names.yaml`、4 处文档。
6. **退役 spec**：核对 → 删除 `openspec/specs/and-host-govern/`。
7. **守卫与测试**：`check_skill_contracts.py`、`check_skill_residue.py`、`and-host-govern` 的 9 份 ps1 测试全绿；`openspec validate` 全绿。
8. **旧名终检前移到 merge 之后**（`AGENTS-skill.md` §二 既有纪律）：merge 与归档之后再跑一次四面 + 旧名终检，防止被忽略产物占住的空壳目录只在长期 worktree 出现。

**回滚**：本 change 全为文本与路径变更，`git revert` 可完整回滚；唯一不可逆动作是删除 `openspec/specs/and-host-govern/`——该目录内容已在 git 历史中，回滚即恢复。

## Open Questions

无。
