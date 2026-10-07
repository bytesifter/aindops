# Tasks

## 1. 共享契约（单一权威先行）

- [x] 1.1 改写 `skills/_shared/references/deploy-contract.md` §一：入口由 `andops.yaml 的 deploy.entry` 改为**标准入口 `deploy/deploy.sh`**（固定路径 + 经 `--help` 识别动词 + 就绪动词 `check --json`）；验证：文件中无 `deploy.entry` 表述，含「标准入口 deploy/deploy.sh」与「就绪读面 check」
- [x] 1.2 同文件新增/改写 §三：git 级接口（`seed = 当前分支`；入口负责"以该 ref 构建并部署"；`[禁止]` skill 自行 clone / init / 搬运源码 / 诊断环境）；验证：含「git 级」与四条禁止
- [x] 1.3 同文件新增「未就绪三态」（① 未声明 / ② 未就绪 / ③ 无运行时）与两条约定（ensure-ready 归入口；破坏性动作由入口自身门禁、skill 不替入口拍板）；验证：含三态表与两条约定
- [x] 1.4 同文件 §四 清理归属改写：ns 主（and-admit）/ 兜底（and-tidy）不变；新增「worktree / 分支：合并后 and-admit 删 + and-tidy 审计与兜底」；验证：含归属说明
- [x] 1.5 同文件尾部 `最后更新` / `版本` bump；验证：日期与版本号已更新

## 2. and-qualify（feature 侧）

- [x] 2.1 `skills/and-qualify/SKILL.md`：安全红线由 `deploy.entry` 改为标准入口；新增「环境就绪前置（ensure-ready）」义务与未就绪处置；验证：含「标准入口 deploy/deploy.sh」「ensure-ready」「未就绪三态」
- [x] 2.2 `skills/and-qualify/references/verify-standards.md` §五 改写为 git 级接口 + ensure-ready + 主动就绪判定；验证：无「部署当前分支」式过度主张，含 `seed = 当前分支` 与就绪判定
- [x] 2.3 同文件三态 / 停止纪律补「未就绪」出口（提示、不阻断闭环）；验证：含未就绪 → 提示且不判目标塌
- [x] 2.4 同文件 `最后更新` / `版本` bump；验证：日期与版本号已更新

## 3. and-admit（master 侧准入）

- [x] 3.1 `skills/and-admit/SKILL.md`：义务新增「合并后删该 feature 的 worktree + 分支 + 核查结果」；集成验证改标准入口 + ensure-ready；验证：含两条义务
- [x] 3.2 `skills/and-admit/references/integration-standards.md` §四 增「删 worktree + 分支 + 核查」；§九 集成验证改标准入口 + ensure-ready；验证：含删除 + 核查与标准入口
- [x] 3.3 同文件补未就绪处置；验证：含未就绪三态引用
- [x] 3.4 同文件 `最后更新` / `版本` bump；验证：日期与版本号已更新

## 4. and-tidy（环境看管）

- [x] 4.1 `skills/and-tidy/SKILL.md`：角色改为「审计 + 兜底」；义务新增「清理审计（ns / worktree / 分支）+ 兜底删」；验证：含审计与兜底两条义务
- [x] 4.2 `skills/and-tidy/references/governance-standards.md` §四 改写：worktree / 分支删除动作迁出（归 and-admit 合并时），本 skill 审计 + 兜底；验证：§四含审计 / 兜底，无「本 skill 主责删 worktree/分支」表述
- [x] 4.3 同文件 ns 回收口径改经标准入口；验证：含标准入口引用
- [x] 4.4 同文件 `最后更新` / `版本` bump；验证：日期与版本号已更新

## 5. 项目声明面

- [x] 5.1 `.opencode/andops.yaml` 收敛为单字段 `active`（头部说明角色：唯一项目声明；其余由标准入口识别）；验证：文件仅含 `active` 一个配置键
- [x] 5.2 `skills/**` 内旧字段消费点清零：`git grep -nE "deploy\.entry|deploy\.clean|seed_source|default_env|test\.(unit|integration|e2e)" -- skills`（`profile` 为保留的档位参数名，不计）；验证：0 命中

## 6. 副本同步与文档

- [x] 6.1 同步 `.opencode/skills/{and-qualify,and-admit,and-tidy,_shared}/**` 与 `skills/**`；验证：对应文件 `git diff --no-index` 无差异
- [x] 6.2 `docs/ops-skills-manual.md`：部署三态 / 就绪与清理口径对齐（标准入口、ensure-ready、审计 + 兜底）；验证：含标准入口与审计口径，无 `deploy.entry` 旧表述
- [x] 6.3 三 skill 对声明面的指针一致（指向 `.opencode/andops.yaml` 的 `active`）；验证：grep 三 skill 均引用 `active`

## 7. 终检（集成）

- [x] 7.1 旧口径终检（仅实现面）：`git grep -nE "deploy\.entry|deploy\.clean|seed_source|default_env" -- skills .opencode docs norms cli AGENTS.md`；验证：0 命中（change 自身规划产物按设计命名被删字段，不在扫描面内）
- [x] 7.2 双副本一致终检：`skills/**` 与 `.opencode/skills/**`；验证：`git diff --no-index` 无输出
- [x] 7.3 `openspec validate converge-ops-deploy-contract`；验证：通过（`skip_specs`）
