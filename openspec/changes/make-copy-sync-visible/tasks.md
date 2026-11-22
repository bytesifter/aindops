# Tasks

## 1. 写入不保留 mtime（设计 D1）

- [x] 1.1 编写测试：`test_local_copy_sync.py` 增「同步后副本 mtime ≠ 源 mtime」「内容仍与源一致」用例；验证：先跑出失败断言（TDD 红）
- [x] 1.2 实现：`local_copy_sync.py` 的写入由 `shutil.copy2` 改为「`shutil.copyfile` + `os.utime(now)`」；验证：1.1 用例转绿
- [x] 1.3 集成验证：跑一次真实同步后 `git status` 可见被镜像文件（原为不可见）；验证：`git status --porcelain` 含副本路径，且内容 diff 与源改动一致

## 2. 准出前置复跑（设计 D2）

- [x] 2.1 编写测试：`verify-standards.md` §三 含「副本同步」门且点名 `check_skill_copy_sync.py`；验证：先跑出失败断言
- [x] 2.2 实现：`verify-standards.md` §三 增第 12 门（本轮改 `skills/` → 末次内容提交后复跑；未触及记「不适用」），§二 本地镜像同步条补「结果门」指针；验证：2.1 用例转绿

## 3. 回归

- [x] 3.1 跑 `test_local_copy_sync.py`、`check_skill_copy_sync.py`（源面与副本面各一次）与 `check_contracts.py`；验证：全部 rc=0
- [x] 3.2 复核「同步 → 可见 → 提交」整链：`local_copy_sync.py` → `git status` 有变更 → `check_skill_copy_sync` rc=0；验证：三步输出逐一可复核

## Workflow follow-up

- 归档前满足项目评审要求（由上层治理能力从 `openspec list` 的 `complete` 状态驱动）。
- 合并后由 master 侧 `and update` 再生副本，确认 git 可见性在真实目标面成立。
