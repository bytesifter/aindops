# Tasks

> 本 change 的交付物：三个 ops skill（`and-verify` / `and-integrate` / `and-local-governance`）的「分支 ↔ 环境」生命周期能力（部署 seed 派生 / master 集成验证 / 环境回收）。proposal / design 是过程契约，不是交付物本身。
> 实现走后续 `/opsx-apply`；本 change 为 skill 行为标准变更（`skip_specs: true`），不改 `norms/`、`cli/`；`deploy/`（myagent 仓）为跨仓配套、不属本仓。

## 1. `and-verify`：部署前派生部署 seed

- [x] 1.1 改 `skills/and-verify/SKILL.md` Step 4：部署前取**当前分支名（剥 `feature/`）**作为部署 seed，随部署入口驱动一并传入；显式声明本 skill **不读、不管前缀**。验证：Step 4 含"seed=当前分支（剥 feature/）"，且无"读 NS_PREFIX / 算全量 ns"表述
- [x] 1.2 改 `skills/and-verify/references/verify-standards.md` §五：写入团队约定「ns = `<项目前缀>-<seed>`；前缀属项目部署配置、由部署入口合成；skill 只给 seed」。验证：§五 含该约定且未复述项目实现细节

## 2. `and-integrate`：master 集成验证（末步 · report-only）

- [x] 2.1 改 `skills/and-integrate/SKILL.md`：流程末步新增「**部署 master（seed=`master`）+ 完整测试（unit + 系统内 + e2e）→ 报告**」。验证：流程含该步、位于推送/归档/M 链之后，且标注**非门禁**（失败仅出报告）
- [x] 2.2 改 `skills/and-integrate/references/integration-standards.md`：新增「master 集成验证」小节（判据/顺序/失败语义 report-only、报告落点），并把"部署在推送之后（镜像从推送代码构建）"写明。验证：标准含该节、失败语义为非门禁、顺序与 SKILL 一致

## 3. `and-local-governance`：清理对象 +环境（ns）

- [x] 3.1 改 `skills/and-local-governance/SKILL.md`：清理链新增「环境（ns）」——退役 worktree / 清理 feature 分支时，顺带 `clean` 对应 `<前缀>-<分支>` namespace（seed 同样为分支）。验证：清理对象由 4 类列到 5 类（+ 环境），回收点与 worktree/分支退役同点
- [x] 3.2 改 `skills/and-local-governance/references/governance-standards.md`：清理规则同步「环境回收」；gate/自保护边界待定项写明（ns 回收仅针对被清理对象的派生 ns）。验证：标准含"环境回收"条目、与 SKILL 一致

## 4. 生成物与跨仓配套登记

- [x] 4.1 执行 `and update` 重生成 `.opencode/skills/`（源仓库场景）。验证：生成物与 `skills/` 源逐字节一致（三个 skill 的 SKILL + references）
- [x] 4.2 在本 change 产物登记**跨仓配套项**（项目 `deploy/` 需接受 seed 并合成 ns）。验证：配套项存在于 change 产物内，**未**写入本仓 `skills/` 或 `norms/`

## 5. 收口校验

- [x] 5.1 `openspec validate add-branch-env-lifecycle` 通过。验证：validate 输出 valid
- [x] 5.2 全仓 grep 复核：三 skill 对 ns 的表述一致（seed 由 skill 给、前缀由 deploy 合成，无"skill 读前缀"残留）。验证：grep 无冲突表述
