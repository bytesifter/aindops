# Design

## Context

缺陷定位在 `check_norm_refs`（`skills/_shared/tests/check_verification_pipeline.py`）的锚点认领段：行内收集 norm 引用（`RE_NORM_REF`）与全部 `§锚`（`RE_ANCHOR`）后，每个锚点绑给「锚点之前最近的 norm 引用」（`before[-1]`）并到该 norms 文件校验锚存在性。该规则不认路径边界——当一行同时含 norm 引用与 `references/*.md` 路径且各自带锚时，references 路径后的锚仍被绑给前一个 norms 文件，产生「章节锚不存在」假阳性（事件链与两次发难记录见 proposal.md - Why）。检查器契约（判据⑤）只承诺校验 norms 引用的锚；`references/*.md` 锚不在其范围。master 现行树经 `24fcb81` 拆行缓解后无复合行，检查器为绿；测试文件为「纯函数 + 子进程 exit」结构，配对逻辑目前内联在 `check_norm_refs` 内、不可直接喂合成行单测。

## Goals / Non-Goals

**Goals**

- 锚点认领语义根修：复合行中锚点归属正确的路径，假阳性消除（复合行写作合法化）
- 配对逻辑可单测：提取纯函数，回归测试用合成行覆盖，不依赖真实 skills 树内容
- 真阳性能力与现有契约面零损失

**Non-Goals**

- 扩面校验（把 `references/*.md` 锚纳入校验，全树 52 行新校验面）——登记为潜在后续迭代，本 change 不做（裁决：边界法，2026-11-06）
- 判据⑤ / `verification-pipeline.md` / norms 任何文本变更
- master 侧 `24fcb81` 拆行的回改（复合行将合法，但拆行版本已是既入库形态，无回改义务）

## Decisions

| 决策 | 内容 | 被否备选 |
|------|------|---------|
| D1 边界认领语义 | 行内「路径类 token」集合 = norm 引用 ∪ 其他路径样 token；锚点的认领者 = 与锚点之间**无其他路径 token** 的最近 norm 引用；无认领者 → 跳过校验（锚归属非 norms 路径，不属判据⑤范围）。效果：复合行 `…AGENTS-docs.md §1.8 …references/verify-standards.md §八…` 中 §1.8 照常校验、§八 不再被误绑 | α 扩面校验：一次点亮 52 行新校验面，存量坏锚会把无关 skill 文件卷进本 change，且判据⑤文本须同步改文——范围蔓延，否；留作后续独立迭代 |
| D2 提取配对纯函数 | 新增纯函数（输入行文本，输出 `[(认领 norm 引用 \| None, 锚原文)]` 序列），`check_norm_refs` 改为消费其结果并保留行走 / 读树 / 基准声明检查职责。回归测试直接调用纯函数喂合成行 | 在 `check_norm_refs` 内直接改：函数扫真实树，合成行只能走端到端子进程验证，回归用例退化且与树内容耦合，否 |
| D3 路径 token 判定 | 保守正则：匹配「含 `/` 的路径样 token」（如 `references/verify-standards.md`、`../_shared/worktree_merge_check.py`）；普通代码段（`` `smoke` ``、`` `test --layer` `` 等）不构成边界。判定面只服务于「终止认领」，不参与校验 | 更宽的「任意内联码段即边界」：会把普通代码词也当边界，语义过松且无收益；更窄的「仅 `.md` 路径」：会漏 `.py` / `.sh` 引用后的锚，否 |
| D4 真阳性与既有语义保留 | 「锚真缺失」的检出能力不变（认领成功且锚不存在仍产出 hit）；`AGENTS-x.md` 占位符跳过、「引用基准」声明检查、引用不可解析 hit 全部保留。**master 现行树扫描结果零变化**作为回归锁（拆行后无复合行，配对结果应逐行一致） | —— |
| D5 落盘与取证顺序 | 本 change 的迭代三方案（`dev-notes/{requirements,proposals,test-plans}/`）作为实施任务**先于**任何取证落盘；全部非证据文件（含 `local_copy_sync.py` 装配面回写）提交完毕后才取证——指纹计入三方案与源码（wire-plan-stance-assembly D1 终态 A），rebind 与 runner-go 两轮均踩过「取证后材料变更 → 证据 stale → 重跑」的坑，本轮以任务排序消除 | —— |

## Risks / Trade-offs

- [路径正则漏判某种写法，边界不生效] → 失败方向是「维持旧行为」（误报仍现），不产生漏报；unit 全绿过门禁的同时若人工发现复合行误报残留，回补正则即可，方向安全
- [锚点出现于行首 norm 引用之前] → 现状即跳过（`before` 为空 continue），边界法语义与之自然衔接，无行为变化
- [纯函数提取触碰既有用例] → 既有 10 个用例全部走模块常量与 `check_*` 级函数，不触碰配对内部；纯函数为纯新增，既有用例理论零影响（全量单测兜底）
- [复合行合法化后团队写法回潮] → 属预期收益而非风险（假阳性已根除）；真阳性（锚真缺失）仍被检出，检查器守护能力不降

## Migration Plan

单实现文件 + 单测试文件 + 装配面镜像同步，无数据迁移、无外部依赖变更。回滚 = revert 配对语义提交（D1/D2/D3 同一提交族），恢复 `before[-1]` 旧行为；拆行缓解（master 侧）与本 change 互不依赖，回滚不产生新误报面。

## Open Questions

（无——γ/α 范围已裁决；配对纯函数命名属实施细节，不构成开放问题。）
