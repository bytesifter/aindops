# Tasks

## 1. 规范正文：`norms/AGENTS-skill.md`

- [x] 1.1 建文件并写「定位与加载」节（触发条件：开发 / 修改 `skills/` 下 skill；入口 = andops 源仓库）与「依赖的元规则」节（引用 `AGENTS.md §六` 单一权威族 / §六.5 默认值 / §六.8 准入）；验证：文件存在，含这两节，引用用 `§x.y` 锚
- [x] 1.2 写「分层模型与独占边界」节（L1–L7 若干层 + 每层「独占 / [禁止]」表；状态→机制·契约、动作→策略、数值→项目声明、编排→SKILL）；验证：表覆盖全部层，且含「动作归策略层、数值归项目声明层」表述
- [x] 1.3 写「单一权威与引用」节（主题唯一权威、不复述、spec 指针式；引用格式指向 §六.4）；验证：含「[禁止] 复述」与「落地层只引用不替代」要求
- [x] 1.4 写「声明面、生产者与准入」节与「默认值分离」节；验证：含「每个声明面 [必须] 有生产者」「新增面须 init+update 双通道 + 清单登记」与「机制层 [禁止] 内嵌默认常量」表述
- [x] 1.5 写「契约一致性校验」节（动作动词 / 散落默认 / 空头键 / 副本同步 四项；部署面准入已并入「声明面、生产者与准入」节）；验证：含四项校验
- [x] 1.6 写「落地与自举纪律」节与「产物约定」节；验证：含原子落地 / 先校验后行为 / 末端刷 `.opencode/skills/` / dogfood / 回滚点；含目录与 `and-*` 命名空间约定
- [x] 1.7 写「元数据」节（最后更新 / 版本 / 相关文件）并收尾；验证：文件尾含「最后更新」（YYYY-MM-DD）与「版本」（x.y）字段

## 2. 登记与合规

- [x] 2.1 在 `AGENTS.md §二` 触发层登记 `norms/AGENTS-skill.md`（一行：用途 + 触发条件）；验证：`grep -n "AGENTS-skill" AGENTS.md` 命中且仅 §二 一处登记（禁止别处复制清单，§六.1）
- [x] 2.2 合规自检：模态标记（§六.3，[必须]/[禁止]/[推荐]，无 SHALL/MUST）、引用格式（§六.4，`./norms/AGENTS-x.md §x.y`）、元数据（§六.2）；验证：逐条 `grep` 通过

## 3. 联动与自检

- [x] 3.1 更新 `openspec/changes/harden-skill-contract-boundaries/design.md`：D1（分层边界）/ D5（部署面准入）/ D6（一致性校验）的**规则正文改为引用本规范**（保留 change 特有决策）；验证：该 `design.md` 不再正文承载分层/准入/校验规则，仅指针引用（`grep` 确认规则正文已移出），符合 `AGENTS-docs §1.8`
- [x] 3.2 端到端自检：`openspec validate add-skill-authoring-norm --strict` 与 `openspec validate harden-skill-contract-boundaries --strict` 均通过；两 change 在「分层/准入/校验」主题上无重复权威；验证：命令退出码 0，人工确认无重复对峙

## 4. openspec 边界收敛（甲）

- [x] 4.1 修订 `norms/AGENTS-skill.md`：分层模型删 L1（openspec 采用声明）并重编号 L1–L6；§二去 `skip_specs` 机制括注、§四去「spec 指针式」正文改指针、§五例子去 openspec；补一条「范围边界」指针至 `./norms/AGENTS-openspec.md`；验证：无 openspec 机制正文，`grep -n "openspec"` 仅剩指针 / 位置（§一 范围边界 / §九 andops-cli / 相关文件），无机制段落
- [x] 4.2 在 `norms/AGENTS-openspec.md` 接收「skill 采用声明（openspec spec）[必须] 为指针式（只声明采用与指向，不复述 `references/` 行为正文）」规则（否则该规则无权威）；验证：该规范含此条，且 `AGENTS-skill.md` 以指针引用它
- [x] 4.3 自检：`openspec validate add-skill-authoring-norm --strict` 通过；skill 规范与 openspec 规范在 openspec 主题上无重复权威；验证：退出码 0

## 5. 产物规范化改型

- [x] 5.1 重写 `norms/AGENTS-skill.md` 为**产物规范**：补外部锚（Agent Skills 官方规范 / 最佳实践，含链接），重排为「产物形态 / 目录与命名 / SKILL.md 结构 / references 与脚本 / 采用声明与分发 / 归属与落点 / 元数据」；**删除**「声明面·生产者·准入 / 默认值分离 / 契约一致性校验 / 落地与自举纪律」四块（方法 / 机制）；验证：文件仅含产物形态，含 Agent Skills 引用与「渐进披露 / ≤500 行」标准要点，无方法 / 机制节
- [x] 5.2 `openspec/changes/harden-skill-contract-boundaries/design.md` **收回 D5/D6**（去指向本规范 §五/§七 的指针，改回自含）；D1 保留（指向保留的落点节）；验证：harden `design.md` 无指向已删节的指针，`openspec validate harden-skill-contract-boundaries --strict` 通过
- [x] 5.3 自检：`norms/AGENTS-skill.md` 无方法 / 机制节；`openspec validate add-skill-authoring-norm --strict` 通过；验证：退出码 0
