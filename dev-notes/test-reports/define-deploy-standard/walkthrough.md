# 集成验证报告：define-deploy-standard

> 本报告是 change `define-deploy-standard` 的**三场景走查**（§9.1）：按 `norms/AGENTS-deploy.md` 重述收口 / 看管 skill 各自调的入口动词与回收对象，确认三场景闭环、每个 seed 的三对象均有主 + 兜底归属，且规范无点名 skill。
> 本 change 为规范 / skill 行为变更（`skip_specs`，无代码），故为**设计级走查**，非运行期测试。

## 一、对象与归属

| 对象 | 域 | 主回收 | 兜底 / 审计 |
|------|----|--------|-------------|
| 目标机工作树 | 目标域 | 收口（分支生命终点，`recycle`） | 看管（清单读面求差 + `recycle`） |
| 命名空间 `ns` | 目标域 | 收口（`recycle`） | 看管（兜底） |
| 镜像 tag | 目标域 | 收口（`recycle`） | 看管（兜底） |
| 本地工作树 | 本地域 | 收口（合并后 `git worktree remove`） | 看管（审计） |
| 分支 | 本地域 | 收口（合并后 `git branch -d`） | 看管（审计） |

## 二、三场景走查

| 场景 | 入口动词 | 建立 / 回收的目标机对象 | 闭环判定 |
|------|----------|------------------------|----------|
| and-qualify（feature 侧） | `check` → `provision`（seed=当前分支）→ 构建 / 部署（经入口） | 建立 seed 三派生对象 | ✔ 先推后部署（分支可 fetch）；测试经入口动词；证据随分支再次推送 |
| and-admit（master 侧） | `recycle`（seed=被合并分支）→ `provision`（seed=master）→ 构建 / 部署 | 回收被合并分支三对象；建立 master 供给 | ✔ 三对象随分支退役；集成验证驱动 `provision(master)` |
| and-tidy（看管） | 清单读面（`--json`）→ `recycle`（孤儿 seed） | 审计 + 兜底回收三对象 | ✔ 求差（已供给 - 存活分支 - master）= 孤儿 |

## 三、一致性检查

- **每 seed 三对象均有主 + 兜底归属**：✔（见 §一）。
- **规范无点名 skill**：✔ `grep -nE "and-admit|and-tidy|and-qualify" norms/AGENTS-deploy.md` 无匹配（规范用「收口 skill（生命终点）/ 看管 skill」通用措辞）。
- **边界单一权威**：✔ 边界正文在规范 §六；`skills/_shared/references/safety-redlines.md` §二 仅指针。
- **术语消歧**：✔ 规范 §六 定义「本地工作树 / 目标机工作树」；skill 侧回收 / 部署条款均带限定语。
- **先推后拉不变量**：✔ `and-qualify` 顺序（推送 → 供给 + 部署）；规范 §四 记为该不变量。

## 四、结论

三场景闭环通过：目标机 seed 三对象（目标机工作树 / `ns` / 镜像 tag）均具备主 + 兜底归属；边界与术语收敛到 `norms/AGENTS-deploy.md` 单一权威；规范未点名具体 skill。

**关键风险**：跨仓未兑现（myagent 未实现 `provision` / `recycle` / 清单读面 / rev tag 前，环境层落三态「未执行」，不阻断闭环）。

**最后更新**：2026-10-07
