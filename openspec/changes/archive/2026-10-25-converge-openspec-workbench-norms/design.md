# Design: converge-openspec-workbench-norms

## Context

见 proposal.md——Why 与 What Changes。三处瑕疵的探索证据链在 change `remove-specs` 的实施与探索会话中形成：5.4 违规任务行（收口指派写进 tasks）实证了「权威源错置 + 钩子依赖 AI 自觉」的组合弱点；适用场景判据缺失经全规范检索确认（仅三条间接信号：细化链末端、skip_specs、历史实践）。

迁移素材已核对：`AGENTS-test.md` §4.1 全文（TDD 排列表、三类任务归类、任务内容边界、收口指派禁令、闭环触发归上层）主题统一为「工作台产物组织」，整体搬迁成立；`AGENTS-openspec.md` §二 现为一行委托指针，反向承接即恢复单一权威的自然位置。

## Goals / Non-Goals

**Goals:**

- 工作台体例在 `AGENTS-openspec.md` 单点齐备：适用场景判据（§一）+ tasks 组织规则（§二）+ 钩子表（§三）+ 边界与分治，标题与内容一致。
- `AGENTS-test.md` 回归纯测试主题（测试对象 / 目录 / 计划证据 / 质量门禁 / 执行顺序 / 语言专项）。
- 规则实质内容零变化，`check_norms.py` 保持 0 errors。

**Non-Goals:**

- 不修改任何规则的实质语义（搬移不改写；判据是唯一新增）。
- 不新增机械守卫（钩子表的「报告留痕」执行面弱点已在 remove-specs design 记录，留后续）。
- 不处理 AGENTS-project.md L93「工具依赖」表述与 config [必须] 的口径关系（两文件分工自洽，非本主题）。

## Decisions

### 1. 判据措辞采用探索期已裁定草案（宽解）

「openspec change 承载**迭代交付类工作**——有实现物、有验证物的工作单元（能力 / 规范 / 文档 / 工具的演进皆属之，即业务实现与业务测试）；[禁止] 承载流程编排（收口 / 归档 / 推送指派，判据见 `./norms/AGENTS-test.md` §四.1 → 迁家后为 §二）与纯探索（探索走会话探索模式，结论落 design.md 或另立 change）。」备选窄解（只认业务实现与业务测试）已否——会将 docs/articles/norms 的历史 change 实践判出界。

### 2. 搬迁 = 反转既有委托方向，而非新建

`AGENTS-openspec.md` §二 现在就是「见 AGENTS-test §四.1」的委托指针——迁家即将正文填入 §二、`AGENTS-test.md` §4.1 反向改为一行指针。这保持宪法 §六.7 单一权威：主题「tasks.md 组织规则」自始只有一个权威位置，只是位置从 test 换到 openspec。

### 3. `AGENTS-test.md` §4.1 保留章位、改为指针章

§四章「测试过程」的 4.1/4.2/4.3 结构不变（4.1 成为指针小节），避免章号重排引发的锚点断链（`check_norms` 引用锚解析 + 外部「§4.1」引用）。指针行同时声明测试过程仍归本规范（§4.2 / §4.3）。

### 4. 标题改「OpenSpec 变更工作台规范」

H1 与文件内自我描述同步去「Skill 协作契约」旧名；不改文件名（`AGENTS-openspec.md` 的 openspec 语义仍准确，改名会触发宪法层引用面清扫，收益不成比例）。

### 5. 引用面同步以 grep 实测为准

已知命中：`AGENTS-openspec.md` §三钩子表 5 行「依据」列、§二指针自身；未知命中以 `git grep "AGENTS-test.md §四.1|§4.1"` 全 norm/docs 面清点后逐条改指。收口核对纳入任务。

## Risks / Trade-offs

- [搬移后规范间引用断链（锚点指向旧位置）] → 任务含全仓 grep 清点与逐条改指；`check_norms.py` 的引用锚解析为机械兜底。
- [「★ 实现代码任务后跑测试」条款随主题搬迁后，测试视角读者在 AGENTS-test 找不到它] → §4.1 指针行显式写明「tasks 排列与 TDD 配对规则见 AGENTS-openspec §二」；AGENTS-test §4.2 质量门禁本身仍覆盖「测试必须真跑」的纪律。
- [规则实质被搬移过程意外改写] → 任务要求「正文逐句照搬、仅改文件内引用锚」，搬迁 diff 以对照核对收口。

## Migration Plan

顺序：① AGENTS-openspec.md（标题 + §一判据 + §二正文）→ ② AGENTS-test.md §4.1 指针化 → ③ 引用面同步（钩子表 + 全仓 grep 命中）→ ④ `check_norms.py .` 全绿收口。回滚：单分支串行提交，git revert 整体回退。

## Open Questions

（无——判据措辞、落点、搬移范围均已裁定。）
