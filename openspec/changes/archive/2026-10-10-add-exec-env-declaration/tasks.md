# Tasks

## 1. 共享读取契约

- [x] 1.1 在 `skills/_shared/references/base-definition.md` 增「执行环境声明」读取契约（skill [必须] 读 `.opencode/exec-env.local.env` 的 `POSIX_SHELL`；缺失回退 `bash`；探测仅归 `and-doctor`），并让 `and-doctor` 的 `SKILL.md` 指针引用它。验证：契约文本存在，且 `SKILL.md` 有指向该契约的指针。

## 2. and-doctor 新增「执行环境面」

- [x] 2.1 `skills/and-doctor/references/doctor-standards.md`：诊断阶梯新增「执行环境面」（存在 / `POSIX_SHELL` 合法 / 已被 gitignore），修复白名单加入 `.opencode/exec-env.local.env`。验证：文本含该面与白名单条目。
- [x] 2.2 `skills/and-doctor/SKILL.md`：操作对象 / 目标终态 / 义务 / 反触发更新为「配置 + 检测」并含执行环境面。验证：四处文本一致指向该面。
- [x] 2.3 `skills/and-doctor/scripts/checks/check.sh`：新增只读检测项（本地面存在 / 键合法 / 被 gitignore）。验证：`bash skills/and-doctor/scripts/checks/check.sh --json` 输出含该面且 JSON 合法。

## 3. 边界重划与手册

- [x] 3.1 `skills/and-doctor/references/doctor-standards.md` §二/§七：把「[禁止] 判运行时 / 执行前置」重划为「A（部署运行时 / 环境就绪）归 ops / `and-machine`；B（执行环境）以声明归配置层」。验证：文本不再含禁 B 的歧义句。
- [x] 3.2 `docs/ops-skills-manual.md`：skill 一览与要点同步（`and-doctor` = 配置 + 检测，含执行环境面）。验证：一览表与要点段落与该面一致。

## 4. 机械前置与规范对齐

- [x] 4.1 `.gitignore`：增 `.opencode/exec-env.local.env` 条目。验证：`git check-ignore -v .opencode/exec-env.local.env` 命中该条目。
- [x] 4.2 `norms/AGENTS-deploy.md` §七③：把「执行机缺 bash / ssh」重述为能力 / 声明口径（读声明、缺则回退；探测归 `and-doctor`）。验证：文本对齐，`python skills/_shared/tests/check_norms.py` 通过。
- [x] 4.3 `skills/and-qualify/references/verify-standards.md` §七③：去除对规范 §七③ 的复述，改指针引用。验证：文本无复述、只留指针。

## 5. 副本同步

- [x] 5.1 同步 `.opencode/skills/and-doctor/` 与 `.opencode/skills/_shared/` 副本（经 `and update` 或等价拷贝）。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 通过。

## 6. 集成验证

- [x] 6.1 在 andops 仓运行 `bash skills/and-doctor/scripts/checks/check.sh --json`，确认执行环境面出现且整体结论合理。验证：`--json` 含该面且退出码符合预期。
- [x] 6.2 构造样例 `.opencode/exec-env.local.env`（如指向 Git Bash 的 `bash`），确认其被忽略且读取契约成立。验证：`git check-ignore` 命中 + 契约文本（任务 1.1）存在。
