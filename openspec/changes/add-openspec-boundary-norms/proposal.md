# Proposal

## Why

规范体系对「openspec 与 AGENTS-*.md 的边界」只有零散表述：`AGENTS.md` §六.9 只说了「规范内容变更走 skip_specs、specs 只保留 skill 行为契约」（防守性），`AGENTS-docs.md` §1.8 有局部权威边界（dev-notes/docs 权威、openspec 加工/引用），`AGENTS-test.md` §3.2 有一句「报告不进 openspec」。但「openspec 是加工引擎、AGENTS-*.md 是规则层、成果物 vs 加工工具、关系继承、自指闭环」这套完整认知**没有一处成文**——每次使用 openspec 都要重新推导，容易搞混，也影响在项目间的一致性。

## What Changes

- **修改** `./norms/AGENTS-openspec.md`：开头新增「openspec 与规范体系的边界」一节（作为新的 §一，原 §一 及后续顺延），正文含五条：openspec 是加工执行引擎 / 规则层定义引擎的团队约定（工具原生强制除外）；成果物 vs 加工工具；规范内容变更走 skip_specs；关系继承（项目经 AGENTS.md 指针继承本边界）；自指闭环（规范修改也走 openspec 加工）
- **修改** `AGENTS.md` §六.9：补一句指针指向 `./norms/AGENTS-openspec.md` §一，保持 §六 精简
- 本 change 为纯规范正文变更，不产生任何行为 spec 变更，`.openspec.yaml` 声明 `skip_specs: true`（对齐 `AGENTS.md` §六.9）。

## Capabilities

### New Capabilities

无（本 change 为规范内容变更，已声明 `skip_specs: true`，不建行为 spec）。

### Modified Capabilities

无（不修改任何 `openspec/specs/` 下能力）。

## Impact

- **规范体系**：`./norms/AGENTS-openspec.md` 新增 §一 边界总纲（原 §一 tasks 组织规则顺延为 §二，后续小节顺延）；`AGENTS.md` §六.9 补指针；两个文件尾部元数据「最后更新 / 版本」同步更新（对齐 §六.2）。
- **一致性**：openspec 与 AGENTS-*.md 的关系在规范层有唯一权威表述，杜绝散落推导；其他项目经 AGENTS.md 指针继承同一认知。
- **无代码 / 无 API / 无 spec 变更**：不触碰任何 `openspec/specs/`、`skills/`、`cli/`、`.opencode/`。
