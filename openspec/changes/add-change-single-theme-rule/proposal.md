# Proposal

## Why

`openspec` 只把 `change` 定义为「变更单元」（`norms/AGENTS-glossary.md` §二），规范体系**从未定义 change 的边界 / 粒度**——一个 change 能承载多少主题、能否跨主题，无处可依。`norms/AGENTS-openspec.md` §一 讲 openspec 与规范体系的边界、§二 讲 tasks 组织，均不覆盖此点。

后果是「一 change 捆多主题」缺乏评审与上游审计依据。近 5 天围绕 deploy / machine 契约的归档 change 约十余个，多为多能力捆绑（如镜像 + 网络 + 配置同批），诊断中引用的「一 change 一能力」实际是一条**不在规范里的原则**。需补一条最小规则为其立据。

## What Changes

- 在 `norms/AGENTS-openspec.md` 新增一条 change 边界规则：**[必须] 一个 change 只承载同一主题**（同一目标 / 同一能力面）；出现跨主题内容时 [必须] 拆分为多个 change。
- **只定这一条**（change 的单项目边界、粒度判据、附带项处理等均暫不定，留待后续按需）。
- 更新 `norms/AGENTS-openspec.md` 的「最后更新 / 版本」元数据。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无——纯规范内容变更，无 spec 级行为契约变化；按 `AGENTS.md` §六.9 本 change 在 `.openspec.yaml` 声明 `skip_specs: true`）

## Impact

- **修改规范文件**：`norms/AGENTS-openspec.md`
- **明确不改**：`norms/AGENTS-glossary.md`（其 `change` 指针仍指向 `AGENTS-openspec.md` §一，保持有效）；任何 skill / CLI 代码
- **spec**：无 delta（`skip_specs: true`）
- **校验**：运行 `skills/_shared/tests/check_norms.py` 与 `openspec validate add-change-single-theme-rule`
