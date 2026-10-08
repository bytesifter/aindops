# Tasks

## 1. 规范重写（`norms/AGENTS-deploy.md` 1.0 → 2.0）

- [x] 1.1 按 design D1 重写 §边界/§分工：轴由「本地域 / 目标域」改为「**git 归 skill / runtime 归入口**」，并明确入口在目标机本地执行。验证：文件含「git 归 skill」「runtime 归入口」「入口在目标机本地执行」，且不再出现「本地域 / 目标域」「入口从持有项目仓的执行机驱动」。
- [x] 1.2 重写 §入口契约：固定路径 `deploy/deploy.sh` + 动词 `build / up / check / smoke / recycle` + `check --json`（含凭据缺失 reason）；删除 `provision`、清单读面、`--help` 识别机制、禁止声明式入口字段。验证：grep `provision`、`清单读面`、`--help`、`声明式` 在该文件无命中；`build/up/check/smoke/recycle` 齐备。
- [x] 1.3 重写 §seed 与身份 + §目录约定：`seed` = 分支名、`ns = <前缀>-<seed>` 与镜像 tag 由入口派生、镜像绑 rev；目录约定（`~/.andops/repos/<project>.git` + `~/.andops/worktrees/<project>/<seed>`）升为共享契约、路径为 seed 纯函数、入口不读路径。验证：各条存在；不再含「消费方禁止读取或拼接路径」。
- [x] 1.4 保留并核对不变量 + §基线 + §就绪三态 + §清理归属：先推后拉、三对象同生共死、回收拆分（worktree→skill / ns+tag→入口）、目标机 git 破坏性归 skill 自守、人两件。验证：各条存在且与 design D5/D7/D8 措辞一致；版本改 `2.0`；结尾「最后更新 / 版本 / 相关文件」齐全。

## 2. 登记与术语同步

- [x] 2.1 更新 `AGENTS.md` §二 中 `norms/AGENTS-deploy.md` 那行的描述为新口径（入口本地执行 / git 归 skill / seed 派生 / 就绪三态），并按 §六.2 更新尾字段。验证：该行不再含「必须动词与读面 / git 级身份与 seed / 目标机基线」旧措辞；尾「版本」已递增。
- [x] 2.2 更新 `norms/AGENTS-glossary.md` 三条术语（部署接口规范 / 目标机工作树 / seed 派生三对象）的指针与描述，使其与新版一致。验证：三条存在、指向新版 §锚、描述含新口径。
- [x] 2.3 复核 `norms/AGENTS-skill.md` §六 落点行（「项目接口规范 → `norms/AGENTS-*.md`」）是否仍成立，成立则不动、不成立则更新。验证：grep 无与新模型矛盾的旧口径，或已更新。

## 3. 三件套部署/回收段重写

- [x] 3.1 重写 `skills/and-qualify/references/verify-standards.md` §三/§五：供给改为 skill 直驱目标机 git（确保 base clone → `git worktree add <迭代分支>`）→ `cd <worktree>/deploy` → 驱动入口动词（build/up/check/smoke）；`and-qualify/SKILL.md` 对应义务同步。验证：§三 顺序含「推送 → git worktree 检出 → cd deploy → build/up」；grep `provision` 在 and-qualify 无命中。
- [x] 3.2 重写 `skills/and-admit/references/integration-standards.md` §四/§九：回收拆为「目标机 worktree 归 skill（`git worktree remove`）+ 入口 `recycle --env <活跃环境> --seed <分支>`（ns + 镜像 tag）」；集成验证改用同一供给模型；`and-admit/SKILL.md` 对应义务同步。验证：§四 含「worktree 归 skill / ns+tag 归入口」；§九 无 `provision`。
- [x] 3.3 重写 `skills/and-tidy/references/governance-standards.md` §四：审计/兜底目标机 worktree（`git worktree list` 求差）+ 入口 `recycle`；补齐 `recycle --env <活跃环境> --seed <分支>` 的 `--env`。验证：§四 含 `--env`、含「git worktree list 求差」；`and-tidy/SKILL.md` 对应义务同步。
- [x] 3.4 更新 `skills/_shared/references/safety-redlines.md` §二：改为「git 归 skill / runtime 归入口」，新增「目标机 git 破坏性动作由 skill 自守（禁 `-D` / `--force`，拒绝即停）」。验证：§二 不再复述「目标域写归入口独占」旧口径；含 git 自守条；尾字段更新。
- [x] 3.5 更新 `skills/_shared/templates/governance-report.md`「环境回收」节：`clean` 旧口径改 `recycle`，列全 seed 三对象（worktree / ns / 镜像 tag）。验证：该节含 `recycle` 与三对象、无 `clean`。

## 4. 文档与迭代需求

- [x] 4.1 更新 `docs/ops-skills-manual.md` §五（集群操作与 ns）：部署驱动段改新模型。验证：§五 含「skill 直驱目标机 git」「cd worktree/deploy」「入口本地执行」，无 `provision`。
- [x] 4.2 更新 `docs/process-vision.md` 部署形态段（「入口 `provision` 按 seed 建目标机工作树…」）：改为 skill 供给 + 入口本地执行口径。验证：该段含「git 归 skill / runtime 归入口」或等价表述，无 `provision`。
- [x] 4.3 新增 `dev-notes/requirements/deploy-target-local-git-supply/README.md`（迭代层权威需求）：含目标形态、参照实现（myagent：入口本地执行 + seed 派生路径 + rev tag + 回收拆分）、迁移/回滚三节。验证：文件存在且含三节；openspec change 的 proposal/design 引用本文档而非复述。

## 5. 副本一致性与契约自检

- [x] 5.1 同步 `.opencode/skills/**` 副本（本 change 改动的 skill 文件）。验证：`python .opencode/skills/_shared/tests/check_skill_copy_sync.py` 报告 0 处不一致。
- [x] 5.2 跑契约自检脚本，确认新表述未触发失败。验证：`python .opencode/skills/_shared/tests/check_no_action_verbs.py`、`check_declaration_keys.py`、`check_no_loose_defaults.py`、`check_norms.py <norm_root>` 通过（或按需登记例外）。
- [x] 5.3 全仓术语复查。验证：`grep -rn "worktree" skills/ norms/AGENTS-deploy.md` 每条均带「本地 / 目标机」限定语。

## 6. 集成验证（跨组）

- [x] 6.1 三场景走查：按新规范重述三件套各自调的 git 动作与入口动词，确认每个 seed 的 worktree / ns / 镜像 tag 均有「主 + 兜底」归属。验证：结论写入 `dev-notes/test-reports/deploy-target-local-git-supply/`。
- [x] 6.2 `openspec validate deploy-target-local-git-supply`（`skip_specs` 通过）+ 引用链终检。验证：命令零错误退出。
