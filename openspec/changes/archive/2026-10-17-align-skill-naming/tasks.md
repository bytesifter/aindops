# Tasks

> 本 change 的交付物：**一份命名规则**（`norms/AGENTS-skill.md` §二）+ **8 个 skill 的标识改名**（五处对齐）+ **一份迭代需求文档**（`dev-notes/requirements/align-skill-naming/`）。proposal / design / tasks 是过程契约，不是交付物本身。
> 执行顺序按依赖：需求基线 → 规则 → 源侧标识改名 → 存量引用替换 → `.opencode/` 重生成 → 集成验证。
> 注：`and-machine-manage` 的 4 个动作（`provision|repair|observe|act`）保持为**入参**，不拆 skill。

## 1. 需求基线与命名规则

- [x] 1.1 产出 `dev-notes/requirements/align-skill-naming/README.md`（需求清单 + 优先级 + 判据摘要 + **下游承接项**）；验证：✅ 文件存在且含四节，"下游承接项"列全 **6 个可分发**改名 skill（`feature`×3 / `env`×2 / `version`×1）的旧→新映射与下游迁移指引（`and-machine-manage` 为仅本仓、不列）
- [x] 1.2 改 `norms/AGENTS-skill.md` §二：把"命名：`and-<name>`"扩为 **`and-<对象>-<动作>`** 规则（段2 = 作用对象、段3 = 施动动作；**两段必填、段序固定**），并同步"最后更新 / 版本"；验证：✅ §二 含该规则与"两段必填 / 段序固定"判据、含对象/动作取词判据与示例（版本 2.3→2.4）。注：`check_norms.py` 在 master 上**本就红**（根 `AGENTS.md` 为 182B 指针桩，§锚缺失 ×28），归在飞分支 `feature/restore-agents-md-index`，非本 change 引入

## 2. 源侧标识改名（五处对齐之前两处）

- [x] 2.1 `git mv` 改名 8 个 `skills/<old> → <new>`（`qualify→feature-qualify`、`admit→feature-admit`、`discard→feature-discard`、`tidy→env-tidy`、`readiness→env-ready`、`release→version-release`、`machine→machine-manage`、`validate-article→article-validate`）并改各 `SKILL.md` frontmatter `name`；验证：✅ 8 个目录名 == 各自 `SKILL.md` 的 `name`（见 5.2），无旧名目录残留
- [x] 2.2 `git mv` 改名 8 个 `openspec/specs/<old> → <new>`；验证：✅ **实为 7 个**（`and-release` 无 spec —— 占位 skill 的既有例外，原任务文字"8 个"有误）；spec 目录名 == spec 内能力 ID，内容仅名字变更

## 3. 存量引用替换（保一致）

- [x] 3.1 替换各 skill **自引用**：`SKILL.md` / `references/*-standards.md` / `scripts/` / `tests/` 内指向自身名的文本与路径；验证：✅ 8 个 skill 目录内 grep 旧名 = 0（见 5.1）；`bash -n` **29/29 脚本通过**；`and-machine-manage/tests/` **4/5 绿**（floor 13/13、invariants 11/11、provision-dag PASS、image-name-align PASS）——`observe-readonly.test.sh` 自身声明"前置：目标机可达（默认 101）"，**环境受限未跑**
- [x] 3.2 替换**跨 skill 引用**：各 skill「反触发」节的互指与 `skills/_shared/references/{base-definition,safety-redlines}.md` 文本；验证：✅ `git grep` 旧名（`skills/` 树内）= 0（见 5.1）
- [x] 3.3 替换**规范 / 文档 / CLI / 配置注记**：`norms/*`、`docs/*`、`cli/`、`.opencode/{andops.yaml,.andops-manifest.json}`、`.opencode/machines/*.env`（注释）；验证：✅ `git grep` 旧名（排除 `openspec/changes/**`、`dev-notes/**`、`articles/**`）= 0（见 5.1）。口径：change 产物是**记录**，历史与在飞一律不改；活面零旧名
- [x] 3.4 在 `norms/AGENTS-glossary.md` 记一笔 **`feature`（技能作用对象）↔ `change`（openspec 实体）的粒度辨识**（`feature ⊃ change`）；验证：✅ 新增 `feature` 词条（实体，"feature ⊃ change"），并把 `change` 词条改为"openspec 变更单元（**feature 之内的单元**）"，二者互指（版本 0.5→0.6）

## 4. `.opencode/` 重生成

- [x] 4.1 跑 `and update --repo . --yes` 重生成分配副本；验证：✅ `.opencode/commands/` 的 `and-*.md` 数 **12** == `skills/` 下 skill 数 **12**；`check_skill_copy_sync.py` 报**副本同步：0 处不一致**；`prune` 清理 **16** 项退役（8 旧 command + 8 旧 skill 目录）；`.andops-manifest.json` 无旧名

## 5. 集成验证

- [x] 5.1 全仓旧名终检：`git grep -nE "and-(qualify|admit|discard|tidy|readiness|release|machine|validate-article)([^-a-z]|$)"`（排除 `openspec/changes/**`、`dev-notes/**`、`articles/**`）= 0；验证：✅ **0 命中**（末尾 `([^-a-z]|$)` 边界是必需的：裸 `and-machine` 会误命中新名 `and-machine-manage`）
- [x] 5.2 五处对齐终检：改名 skill 的「skill 目录名 == `SKILL.md` name == spec ID == command 名 == `.opencode/skills/` 副本目录名」；验证：✅ **7 个 5/5 对齐**（feature×3 / env×2 / machine / article）；`and-version-release` 为 **4/4**（无 spec，占位既有例外）
- [x] 5.3 共享测试与可触发验证：`skills/_shared/tests/`；确认改名 skill 仍可被 CLI 识别 / 触发；验证：✅ pytest **46 passed / 1 failed**——唯一失败为 `test_check_norms.py`（其断言 `check_norms` errors==0，而该值 28 是根 `AGENTS.md` 指针桩的**既存红项**，归 `feature/restore-agents-md-index`，非本 change 引入）；改名的 12 个 `and-*` command 由 `and update` 枚举并部署（见 4.1）
