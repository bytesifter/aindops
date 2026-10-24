# Tasks

> 文档影响分析（`AGENTS-docs.md` §三）：本 change 即规范文档变更，产出物为 `norms/AGENTS-deploy.md` 自身，无其他文档需联动——豁免声明见 proposal.md - Impact。
> 上游引用完整性（`AGENTS-project.md` §6.3）：本 change 为规范体系自指修订（修宪程序，`AGENTS-openspec.md` §一），上游 = 现行 `AGENTS-deploy.md` §三/§四/§八 与事故证据（proposal.md - Why），无缺层。

## 1. §三 recycle 显式指认形态

- [x] 1.1 实现 §三 增补：在现行 `recycle --env <活跃环境> --branch <分支>` 条目旁增加显式指认形态 `recycle --env <活跃环境> --ns <ns> --branch <分支>`（`[必须]` 提供的契约动词形态；目标与归属来源成对给出，归属断言以分支为准；幂等语义与回收范围与派生形态一致；定位存量/迁移回收）。验证：通读 §三动词清单，两形态并列、语义表述无歧义
- [x] 1.2 测试：运行 `python skills/_shared/tests/check_norms.py`，确认表述规范族检查（元数据 / 模态标记 / 引用格式）对本文件全绿。验证：检查器退出 0

## 2. §四 造态政策迁移义务

- [x] 2.1 实现 §四 新增义务条款（派生规则段末、4.1 之前）：① 派生规则为造态政策（每次部署物化为 ns / 镜像 tag / host 对象）；② 凡变更派生规则的 change `[必须]` 携带存量迁移任务——经入口指认能力枚举旧规则物化的存量对象，逐一回收或明确保留并记录处置决定；③ `[禁止]` 以变更时点的一次性核查替代（存量可由自带旧版入口的分支在变更后继续产生，互证 §二.2）。验证：条款与 §二.2 互证成立、引用锚（§三形态）存在、无循环引用
- [x] 2.2 测试：对照 2026-10-22 myagent ns 残留事故逐环节走查修订后规范——派生不命中（§三显式指认可达）、版本偏斜存量（§四义务覆盖）、组合形态契约化（§三文本在）。验证：三环节各有条款锚点，未覆盖项为零或已记录处置

## 3. §八 兜底指针与元数据

- [x] 3.1 实现 §八 增一行指针：主回收/兜底遇「派生不命中但存量在」时经 §三 显式指认形态回收，义务权威在 §四（只指针、不复述规则正文）。验证：§八新增行不含义务正文复述（对照 `AGENTS.md` §六.7）
- [x] 3.2 文档：更新文件尾部元数据——最后更新 2026-10-23、版本 3.3 → 3.4。验证：`check_norms.py` 元数据项通过、无重复元数据行
- [x] 3.3 测试：运行 `python skills/_shared/tests/check_skill_contracts.py`，确认 `and-env-tidy` / `and-feature-admit` / `and-feature-qualify` 各 references 对本规范的引用未失效。验证：检查器退出 0

## Workflow follow-up

- 按 and-feature-qualify / and-feature-admit 流程收口与归档（本 change 为规范变更，已 skip_specs，归档不产生 spec delta）。
- myagent 侧对齐 change（钉死显式指认形态、D8 注释消歧、test Job ttl）另行立项，不属本 change。
