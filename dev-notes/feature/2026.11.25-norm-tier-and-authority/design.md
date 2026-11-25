# 迭代技术方案：norm-tier-and-authority

- 分支：feature/norm-tier-and-authority
- 批次：2026.11.25

## 背景与约束

- 现状只有**加载轴**（横切 / 程序项目 / 文档项目 / 触发）没有**归属轴**（谁能改）：`norms/business/` 无处安放（F-40），核心契约住在 skill 复制面（`safety-redlines` 141 处引用 / 60 文件），语言规范硬编码在 core 正文不可覆盖（F-49 同族）。
- 送达机制与归属被混同：`skills/`（含 `_shared`）走复制、`norms/` 走声明（项目根 `{{ANDOPS_REPO}}/AGENTS.md` 指针），核心契约只能借复制通道送达。
- 同层内容漂移：`readiness-standards.md` 三份（fix 与 warm 字节相同）、`inspection-standards.md` 两份（标题分别写 tidy / discard）。
- 约束：`openspec/` 不设 specs（`skip_specs: true`）；规范 / 标准 / skill 文件遵守 `norms/core/AGENTS-writing.md`；跨体系引用只可指针消费；本仓 change 工件含 `## 触碰路径`。
- 引用面规模：迁移前实测 `norms/AGENTS-` 引用 618 次 / 117 文件，`safety-redlines` 141 次 / 60 文件。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 四层归属模型：核心层 / 流程层 / 默认值层 / 项目扩展层，加载条件降为表内一列 | 归属回答「谁能改」，加载回答「何时加载」，两轴正交；合并后仍答不出可改性 | 按内容类型归一（能力 / 流程 / 项目）：对测试规范等双性质文件歧义 |
| D2 | 归属与送达解耦：`skills/` 复制、`norms/` 声明、默认值「模板 + 复制件」 | 两轴独立；机制只是送达手段，不改变归属 | 把复制当归属：与「核心契约是规范」立场冲突 |
| D3 | 核心层新根 `norms/core/`，skill 侧同名文件降为生成快照（文件名与路径不变） | 141 处引用零改动；权威唯一在 `norms/core/` | 新建 `core/` 根并整体分发（M2）：要改 CLI 与全部分发面，收益仅名词 |
| D4 | 快照生成 `sync_core_snapshot.py` + 双向对拍 `check_core_snapshot.py`（含 `--snapshot-only`） | 权威变更即哈希红；降级口径覆盖跨机不可达 | 只靠 `and update` 生成、仓内不留快照：本仓 skill 运行时也读 `_shared/references/` |
| D5 | 流程层去重为「共享正文 + 薄指针」：正文落 `norms/flow/`，skill 只留调用差异 | 同标准多处拷贝已出现字节级分叉，继续保留只会加速漂移 | 保留每 skill 一份、只改标题：分叉不可机械发现 |
| D6 | 默认值分发泛化：`deployDefaultNorms` 按集循环（business / defaults），每集独立 `.andops-norms.json` 基线 | 沿用 business 已验证语义；语言栈默认接入同一链路 | 默认值只在仓内声明不复制：文本级覆盖无基线可对拍 |
| D7 | 拆分 `AGENTS-code` §三 / `AGENTS-test` 流程段 / `AGENTS-docs` 流程段 | 同一文件不能既不可改又可覆盖；拆分后每份有唯一归属 | 只加文件头 `layer:` 不拆：`AGENTS-code` §三 与其余章节可改性不同 |
| D8 | 术语分野：「架构扩展层」（Port / Adapter）与「项目扩展层」（项目约定）加限定语并互指 | 两概念同名不加区分会互相污染 | 改名其中一处：既有 docs 引用面大，限定语成本更低 |
| D9 | 一次 change 承载语义 + 文件迁移，按阶段提交、每阶段独立验收 | 设计一致、无跨 change 对齐成本；失败能定位到阶段 | 拆成 3 个 change：跨 change 对齐与归档成本更高 |

## 关键取舍

- **快照导致仓内同一正文两份**：接受，因为快照是生成物、带源哈希、由 checker 双向对拍；换来 skill 在目标项目内可读且引用零改动。
- **一次 change 改动 680 个文件的引用**：接受，脚本批量 + `check_norms.resolve_ref` 全仓可达复核；代价是 review 面大，靠阶段提交与映射表定位。
- **流程正文迁 `norms/flow/` 后目标项目依赖指针**：接受 M3 的「同机可达」前提；代价是跨机时流程层无快照降级（记为残余风险，交准入阶段登记）。
- **`--force-norms` 覆盖范围扩大**：接受，两组共用语义；代价是单次覆盖可能同时影响 business 与 defaults，已在 `cli/README.md` 写明。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 已安装 AndOps 的目标项目 | 新增 `norms/defaults/` 分发；基线 `.andops-norms.json` 需入库，否则首轮 `update` 全判 blocked | 否（新增面） | 无 |
| 跨机 / 无 AndOps 仓的目标项目 | 核心层可用 `snapshot-only` 降级；流程层降级口径待定 | 否 | 待登记（残余风险） |
