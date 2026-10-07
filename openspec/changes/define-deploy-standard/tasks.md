# Tasks

> 本 change 只落 **andops 侧**（规范 + skill 行为 + 登记 + 文档）。参照实现（myagent `deploy/`）属外仓，仅以"规范 + 参照实现说明"交付，不在本任务清单内实现。

## 1. 登记（先立权威，后迁正文）

- [x] 1.1 `AGENTS.md` §二 路由表新增一行：`norms/AGENTS-deploy.md`（触发层；触发条件「开发/修改项目 `deploy/` 或运行收口-看管 skill 时」），并按 §六.2 更新文件结尾「最后更新 / 版本」。验证：§二 含该行，且文件尾字段已更新。
- [x] 1.2 `norms/AGENTS-skill.md` §六 落点表新增行「项目接口规范 → `norms/AGENTS-*.md`」（与既有「项目实现 `deploy/deploy.sh`」并列），并更新尾字段。验证：§六 表含该行。
- [x] 1.3 `norms/AGENTS-glossary.md` 新增术语条目（部署接口规范 / 目标机工作树 / seed 派生三对象），指针式（术语 → 权威文件 + §锚）。验证：术语存在且为指针式。

## 2. 建立规范 `norms/AGENTS-deploy.md`

- [x] 2.1 新建 `norms/AGENTS-deploy.md`，含§范围（仅开发/测试机，不含生产）、§入口约定（固定路径 `deploy/deploy.sh`、动词经 `--help`、README 非契约）、§必须动词与读面（`provision`/`recycle` + 就绪读面 `check --json` + 清单读面 `--json`）、§git 级身份与 seed（`--env`/`--seed`；seed → 三派生对象；路径为 seed 纯函数）、§目标机基线（git + `~/.ssh` 密钥 + 专用目录；人两件事）、§边界（本地域 / 目标域 / 跨边不变量）、§三态。**只写 `[必须]`/`[禁止]` + 三态，不写编号步骤**。验证：文件存在，含上述各节，全文无编号流程步骤，且含「仅开发/测试机」范围声明。
- [x] 2.2 规范内消费者措辞**通用化**（不点名 `and-admit`/`and-tidy`，用「收口 skill（生命终点）主回收 / 看管 skill 审计+兜底」）。验证：`grep -nE "and-admit|and-tidy|and-qualify" norms/AGENTS-deploy.md` 无匹配。
- [x] 2.3 规范结尾按 §六.2 附「最后更新 / 版本 / 相关文件」。验证：尾字段齐全。

## 3. 契约上提与引用改写

- [x] 3.1 删除 `skills/_shared/references/deploy-contract.md`（正文已上提为规范）。验证：文件不存在。
- [x] 3.2 改写全部对 `deploy-contract.md` 的引用为团队规范引用（指向 `norms/AGENTS-deploy.md`）。验证：`grep -rn "deploy-contract" skills/ .opencode/skills/` 无残留。
- [x] 3.3 `skills/_shared/references/safety-redlines.md`：保留 skill 红线，删除与规范重复的强制正文，改为指针引用规范。验证：文件不再复述「变更经入口」正文（仅指针），且尾字段更新。

## 4. skill 行为：and-qualify

- [x] 4.1 `skills/and-qualify/SKILL.md`：义务补"驱动入口 `provision`"；红线由"禁止 clone"改为"目标域一律经 `deploy/`"；"分层测试"改为"驱动入口动词（D16）"。验证：含 `provision`、"经 `deploy/`"、测试经入口表述，无"禁止 clone"旧措辞。
- [x] 4.2 `skills/and-qualify/references/verify-standards.md`：§三 顺序改为"固化 → 同步主干 → 冲突 → **推送** → ensure-ready → provision/build/up → 测试 → 报告 → **再次推送**"；§五 补 `provision`/`recycle`、ensure-ready 含凭据、测试经入口。验证：§三 中"推送"在"部署"前、"再次推送"在报告后；§五 含 `provision`、`credentials-missing`。

## 5. skill 行为：and-admit

- [x] 5.1 `skills/and-admit/SKILL.md`：义务改"合并后经 `recycle` 回收 seed 三派生对象 + 核查"；集成验证改"驱动 `provision(master)` + build/up + 完整测试"。验证：含 `recycle`、"三派生对象"、`provision`。
- [x] 5.2 `skills/and-admit/references/integration-standards.md`：§四 回收对象扩为三派生 + 幂等 + 术语限定；§九 集成验证改驱动 `provision`。验证：§四 含"目标机工作树""镜像 tag""幂等"；§九 含 `provision`。

## 6. skill 行为：and-tidy

- [x] 6.1 `skills/and-tidy/SKILL.md`：义务补"审计目标机 seed 派生对象（消费清单读面），发现残留兜底 `recycle`"。验证：含"目标机工作树"、清单读面调用、`recycle`。
- [x] 6.2 `skills/and-tidy/references/governance-standards.md`：§四 审计+兜底对象扩为三派生，`[禁止]` 硬编码目标机路径（须经清单读面），术语限定。验证：§四 含三派生对象、清单读面、"禁止硬编码路径"。

## 7. 副本一致性与契约自检

- [x] 7.1 同步 `.opencode/skills/**` 副本（含删除 `_shared/references/deploy-contract.md` 副本、4.1–6.2 文件、`safety-redlines.md`）。验证：`python .opencode/skills/_shared/tests/check_skill_copy_sync.py` 通过。
- [x] 7.2 跑既有契约自检脚本，确认新增表述未触发失败。验证：`.opencode/skills/_shared/tests/check_no_action_verbs.py`、`check_declaration_keys.py` 通过（或按需登记例外）。
- [x] 7.3 全仓术语复查。验证：`grep -rn "worktree" skills/ norms/AGENTS-deploy.md` 每条均带"本地/目标机"限定。

## 8. 文档与参照实现说明

- [x] 8.1 `docs/ops-skills-manual.md`：更新部署驱动段（`provision`/`recycle`/两读面/先推后部署/人两件事/范围仅测试机）。验证：文档含 `provision`、`recycle`、清单读面、范围声明。
- [x] 8.2 `docs/process-vision.md`：更新环境/部署闭环表述（git 供给 + 本地域/目标域）。验证：含"git 供给"、"本地域/目标域"。
- [x] 8.3 新增 `dev-notes/requirements/<新迭代>/README.md`（迭代层权威需求）：含规范与边界结论 + **myagent 参照实现说明**（`provision`/`recycle`/清单读面语义、`REPO_DIR_ON_TARGET` 改 seed 派生、rev tag、目录约定）。验证：文件存在，含"部署接口规范""参照实现""rev tag"三节。

## 9. 集成验证（仅跨组检查）

- [x] 9.1 三场景走查：按规范重述收口/看管 skill 各自调的入口动词与回收对象，确认三场景闭环、每个 seed 的三对象均有主 + 兜底归属、且规范无点名 skill。验证：结论写入 `dev-notes/test-reports/<change>/`。
- [x] 9.2 `openspec validate define-deploy-standard`（`skip_specs` 通过）+ 引用链终检。验证：命令零错误退出。
