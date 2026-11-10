# 需求：align-runner-image-ownership

> 本文件是 change `align-runner-image-ownership` 的 per-change 需求视图，
> 提取自迭代需求 `../../requirements/add-runner-go-image/README.md`（R-3）。
> 迭代叙事仍为权威：本视图与母本漂移时以母本为准，[禁止] 在此引入母本之外的需求。
> 落地层契约：`openspec/changes/align-runner-image-ownership/`（proposal / design / tasks）。

## 需求清单

| 序号 | 需求 | 优先级 | 判据摘要 | 来源 |
|------|------|--------|----------|------|
| R-3 | runner 镜像在**规范层有归属**：定性为平台服务层的平台件（机器域供给）、不属应用制品清理口径，入口对机器域平台件的依赖在 §二.2 登记为只读消费 | P1 | `norms/AGENTS-deploy.md` §十 机器半枚举含 runner；§八 有平台件口径 + §4.14 指针；glossary 三词条 | 母本 R-3 |

## 判据明细

- `norms/AGENTS-deploy.md` §十：机器半枚举补入「测试执行载体（runner）镜像」，与 runtime / k8s 组件 / CRI 沙箱 / 构建器并列。
- §八：清理归属补「平台件（runner 镜像等）不属应用制品清理口径」，指针指 `machine-standards.md` §4.14（norms → skills 的「产物规则指针」合法形式）。
- §二.2：登记入口测试 Job 对机器域平台件的**只读消费**依赖（仍[禁止]跨域传写指令；缺失处置归机器域、入口只报不就绪）。
- `norms/AGENTS-glossary.md`：新增**平台件**、**应用基础镜像**（词面经 `unify-base-image-naming` 统一）、**测试执行载体（runner）**三词条。
