# Tasks

## 1. 共享引擎补维（对象模型：OpenCode 记录成为一类对象）

- [x] 1.1 在 `skills/_shared/worktree_inventory.py` 增 `projectID` 解析：`GET /api/project` → 取 `canonical == master_dir` 的完整 `id`；[禁止] 用路径前缀；解析失败记原因并跳过 OpenCode 侧对象。验证：对当前项目跑一次盘点，输出中的 `projectID` 为 40 位完整 id 且 `GET /api/worktree` 返回非空。
- [x] 1.2 在 `worktree_inventory.py` 增 `orphan_records` 输出（`worktrees_api` 落在本项目 worktree 根下、且不在 `git_worktrees` 的目录）。验证：扩展 `skills/_shared/tests/test_worktree_inventory.py`，用一个含「记录在、git 无」样例的固定 inventory 断言 `orphan_records` 正确，`python skills/_shared/tests/test_worktree_inventory.py` 通过。
- [x] 1.3 在 `skills/_shared/worktree_classify.py` 将 `orphan_records` 纳入处置清单并施加 D3 判据（①本根②非 git③目录空④非活跃会话落点/当前会话）。验证：扩展 `skills/_shared/tests/test_worktree_classify.py`，覆盖「空且非会话 → 可处置」「被活跃会话占用 → 保留」「非空 → 保留」三类，测试通过。
- [x] 1.4 更新 `skills/_shared/references/inventory-contract.md`：删除「worktree API 无 CLI 回退（git worktree list 已覆盖仓库侧）」错误假设；补 `DELETE /api/worktree {projectID,directory,force}`、`POST /api/worktree/refresh`、`GET /api/debug/location` 契约与 `orphan_records` 字段。验证：文档描述的字段与 1.1–1.3 实际输出一致，且 `check_norms.py` 对相关文件通过。

## 2. 技能删除原语改造（预防·核心）

- [x] 2.1 改 `skills/and-feature-admit/references/integration-standards.md` §四：删除本地工作树由 `git worktree remove` 改为 `DELETE /api/worktree {projectID,directory,force:false}`（worktree 仍可用时）；[禁止] 对 OpenCode 工作树用 `git worktree remove`；失败则保留原状 + 记原因（不回落 git）；删除失败跳过其分支删除。验证：`python skills/_shared/tests/check_norms.py skills/and-feature-admit` 通过，且文中不再出现针对本地工作树的 `git worktree remove` 指令。
- [x] 2.2 改 `skills/and-env-tidy/references/governance-standards.md` §四：兜底原语换为 API 删除；审计判据由「git 是否注销」改为「OpenCode 记录是否已消失」；补「孤儿记录对账」处置（消费 1.2/1.3 的 `orphan_records`）。验证：`check_norms.py skills/and-env-tidy` 通过，且 §四 含新判据与新原语。
- [x] 2.3 改 `skills/and-feature-discard/references/discard-standards.md`：本地 worktree 删除路径同步为 API 删除（未合并/脏经授权才允许 force）。验证：`check_norms.py` 通过，且删除表与正文一致。
- [x] 2.4 同步 `skills/and-feature-admit/SKILL.md`、`skills/and-env-tidy/SKILL.md` 的义务/反触发表述（删除原语、兜底判据），与 2.1/2.2 无冲突。验证：`check_norms.py` 与 `check_no_action_verbs.py` 对两 skill 通过。
- [x] 2.5 改 `skills/_shared/references/safety-redlines.md` §二/§三：增补「本地工作树删除归 OpenCode API」为受控原语，[禁止] 无授权 `force`，失败即停。验证：`check_norms.py skills/_shared` 通过，且模态标记合规。

## 3. 规范对称（norms）

- [x] 3.1 改 `norms/AGENTS-deploy.md`：在「本地工作树 vs 目标机工作树」处补「本地工作树**建/删**归 OpenCode（经其 API），非 git 归 skill」，与既有「创建归 opencode 内置」对称。验证：`python skills/_shared/tests/check_norms.py norms` 通过；引用格式与层归属指针不变。

## 4. 部署副本同步

- [x] 4.1 将 2.x/3.x 的 skill 源改动同步到 `.opencode/skills/**`。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 通过（源与副本一致）。

## 5. 上游反馈

- [x] 5.1 产出 OpenCode 缺陷 issue 文本，覆盖三项：①`DELETE /api/worktree` 对「记录在、worktree 不在」的孤儿返回 400（force 无效）；②记录/location 不随 git worktree 回收；③`POST /api/worktree/refresh` 对孤儿空操作。验证：文本文件存在且三项均含复现步骤（P1–P4 实测）。

## 6. 集成验证

- [x] 6.1 跑完整收口套件：`check_norms.py`、`check_skill_copy_sync.py`、`check_declaration_keys.py`、`check_base_definition.py`、`check_no_action_verbs.py`、`check_no_loose_defaults.py` 及 `skills/_shared/tests/*.py`。验证：全部通过（exit 0）。
- [x] 6.2 `openspec validate fix-worktree-orphan-residue --strict`。验证：报告 valid。
