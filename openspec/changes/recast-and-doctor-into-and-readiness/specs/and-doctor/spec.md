# Spec Delta

## REMOVED Requirements

### Requirement: 自检与修复 skill 采用声明

**Reason**: `and-doctor` 更名为 `and-readiness` 并重画为「项目智能诊断器」（诊断宽 / 修复窄 / 整备）。本 requirement 随旧名作废。

**Migration**: 改用 `and-readiness`（见 `specs/and-readiness/spec.md` 的「项目诊断 skill 采用声明」）。

### Requirement: 可分发

**Reason**: 随 `and-doctor` 更名，本 requirement 由 `and-readiness` 承载。

**Migration**: `and-readiness` 保持可分发（见 `specs/and-readiness/spec.md` 的「可分发」）。

### Requirement: 作用对象与边界

**Reason**: 作用对象与红线重画 —— 旧「仅 `.opencode` 配置层」与「[禁止] 审 `deploy/*` 实现」作废；改为「五面宽诊断 + 修配置窄 + 不修能力，机器/实现只读诊断」。

**Migration**: 见 `specs/and-readiness/spec.md` 的「作用对象（宽诊断）」与「能力边界（诊断宽 · 修复窄 · 不修能力）」。
