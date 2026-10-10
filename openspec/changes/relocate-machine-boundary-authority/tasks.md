# Tasks

## 1. machine-standards 指针化

- [x] 1.1 `skills/and-machine/references/machine-standards.md` §二：删「三段分工」表；改指针 `./norms/AGENTS-deploy.md` §二 / §三 + 保留协调顺序
- [x] 1.2 同文件 §4.3 回收表：应用镜像清理"归应用侧" → "归入口（应用制品），经人工确认后"

## 2. and-machine 解耦 active

- [x] 2.1 `skills/and-machine/SKILL.md`：`machine` 参数改为显式（用户输入驱动）；缺省列 `machines/*.env` 供选；去掉"默认 = active"
- [x] 2.2 `skills/and-machine/references/machine-standards.md` §一 / §三：操作对象表述去"当前取 active"

## 3. 清除 REPO_DIR_ON_TARGET 泄漏

- [x] 3.1 `skills/and-machine/scripts/lib/common.sh`：去掉 `REPO_DIR_ON_TARGET` 读取 / 依赖
- [x] 3.2 `skills/and-machine/scripts/lib/ssh.sh`：同上
- [x] 3.3 全仓库确认 `and-machine` 内无 `REPO_DIR_ON_TARGET` 残留

## 4. 副本与验收

- [x] 4.1 同步 `.opencode/skills/and-machine/**` + 跑 `check_skill_copy_sync.py`
- [x] 4.2 跑 and-machine 自身检查 / shell 语法检查（改动脚本可解析）
- [x] 4.3 复核：machine-standards 不再出现分工表；无"应用侧"
