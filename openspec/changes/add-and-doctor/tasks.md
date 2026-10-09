# Tasks

> 约定（来自 design）：skill 名暂用 `and-doctor`；报告为读面（默认不强制落盘）；本 change 不改 `and-qualify` 门禁。落点：`skills/and-doctor/`。

## 1. Skill 骨架与声明

- [x] 1.1 创建 `skills/and-doctor/SKILL.md`：frontmatter（`name` / `version` / `description` 含正向职责 + 反触发；`metadata.requires.bins` 含 `bash` / `ssh` / `git`；**不设** `distribute:false`，保持可分发），正文含执行入口、入参、义务（自检阶梯 / 引导分档）、停止纪律、标准驱动、脚本表、反触发。验证：文件存在且 frontmatter `description` 能表达"AndOps 自检 + 引导配置"，`and update --yes` 后 `.opencode/commands/and-doctor.md` 与 `.opencode/skills/and-doctor/` 出现、`.andops-manifest.json` 的 `commands`/`skills` 含 `and-doctor`

## 2. 行为标准（references/）

- [x] 2.1 编写 `skills/and-doctor/references/doctor-standards.md`：自检阶梯 L0–L6、语义判据 A（适用性）/ B（语义自洽）/ C（契约质量）、引导分档（诊断 / 幂等 / 人工）、边界红线、源可达性两级口径（D8）、幂等纪律。验证：标准文本逐条覆盖 `openspec/specs` 中 `and-doctor` 的 7 条 requirement 判据，且未复述其他 skill 规范正文
- [x] 2.2 编写 `skills/and-doctor/scripts/checks/check.sh`：**只读**就绪判定（逐面绿 / 红 + 原因，支持 `--json`；不写、不直连集群）。验证：在 andops 仓执行该脚本 `--json`，输出为合法 JSON 且含逐面状态与整体结论

## 3. 自检与引导实现

- [x] 3.1 实现 L0–L6 只读判定编排（经 `SKILL.md` 指令 + `scripts/checks/check.sh`）：工具面/漂移、指针面、声明面、机器声明面、部署入口、执行/目标前置、机器运行时。验证：对 andops 仓跑出自检输出，逐面状态齐全
- [x] 3.2 实现语义判据 A（适用性）：判定项目类型与"是否需要环境配置"。验证：在 andops 仓（文档/规范类）判「环境层不适用」且不引导配机器；对一个含 `deploy/` 的程序项目样例判「需要」
- [x] 3.3 实现语义判据 B（自洽）+ C（契约质量）：`active` ↔ `machines/<active>.env` 对应、机器键自洽 / 不混入项目派生项、`deploy/deploy.sh` 五动词语义。验证：构造 `active` 指向缺失 env、机器键缺项、`check --json` 缺凭据 reason 的样例，三项分别判红并指出不自洽项
- [x] 3.4 实现引导分档 + 报告读面：红项按诊断 / 幂等（经确认，[禁止] 覆盖项目已有值）/ 人工清单分档；报告人读 + `--json`。验证：红项输出含原因与引导；破坏性需求被重定向 `and-machine` 且未执行；`--json` 输出合法

## 4. 文档登记

- [x] 4.1 在 `docs/ops-skills-manual.md` 增列 `and-doctor`（skill 一览 + 生命周期位置：`and init/update` 之后、其他 and-* skill 之前）。验证：手册含 `and-doctor` 行，执行入口与操作对象描述准确
- [x] 4.2 在 `docs/process-vision.md` §五能力现状补"环境就绪 / 配置引导"能力行（由"洞"变为有规范 + 执行 + 证据）。验证：能力现状节含该行，且与 `and-qualify` / `and-machine` 的描述不重叠

## 5. 集成验证

- [x] 5.1 分发验证：在临时下游项目执行 `and init`（或 `and update`），确认 `and-doctor` **可分发**（与不分发的 `and-machine` 相反）。验证：目标 `.opencode/skills/` 与 `.opencode/commands/` 出现 `and-doctor`，且 **不**出现 `and-machine`
- [x] 5.2 端到端走一遍：空 `.opencode` 声明面 → `and-doctor` 自检（红）→ 引导填 `active` + `machines/<active>.env` → 复检（绿），验证幂等（重复执行不产生副作用、不覆盖项目值）。验证：三步输出 + 复检为绿，项目已有值未被改写
- [x] 5.3 `openspec validate add-and-doctor` 通过。验证：命令 exit 0
