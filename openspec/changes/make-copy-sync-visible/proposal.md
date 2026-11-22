# Proposal：副本同步在 git 侧可见（mtime 不再伪装「未改动」）

## Why

`skills/_shared/local_copy_sync.py` 用 `shutil.copy2` 写副本，**保留源文件 mtime**；git 的 stat 缓存据此判「未改动」，于是「工作树已同步、入库副本仍落后」成为静默状态：

- 本轮实测：分支末次提交刷新 `skills/_shared/references/mode-schema.md` 的「最后更新」后未复跑副本同步，合并入 master 时 `.dsh/skills/...` 仍是 `2026-11-14`（`check_skill_copy_sync` rc=1）；`and update` 再生后副本 mtime 与源完全相同（`1795013198.254854`），`git status` / `git add` 均判干净，**touch 后才入库**（F-92）。
- 后果：镜像一致性在 git 历史里静默失真；准出「已同步」声称与提交内容不符；每轮合并后 master 可带红（本轮由 admit 侧 `and update` 再生后随 T1 入库）。

## What Changes

- **副本写入不保留 mtime**：`local_copy_sync.py` 的写入从 `shutil.copy2` 改为「内容复制 + mtime 置为写入时刻」，使 git 立即可见（保持源与副本内容一致，只丢元数据继承）。
- **准出前置复跑**：`verify-standards.md` §三 增「副本同步」门——末次内容提交后跑 `check_skill_copy_sync`，红即不放行。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9；本 change 改同步脚本与准出前置，属实现面）。

### Modified Capabilities

- 无。

## Impact

- **脚本**：`skills/_shared/local_copy_sync.py`（写入方式）。
- **标准**：`skills/and-feature-qualify/references/verify-standards.md`（§三 新增一门）。
- **测试**：`skills/_shared/tests/test_local_copy_sync.py`（mtime 可见性用例）。
- **台账**：F-92（本批已锁定，承接 `2026.11.22-skill-evidence-engine`）。
- **风险**：丢 mtime 继承会让「副本 ≡ 源」的元数据一致性不再成立——只在内容维度成立，属预期（当前缺陷正是元数据继承导致不可见）。
