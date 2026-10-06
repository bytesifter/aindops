# Spec Delta

## REMOVED Requirements

### Requirement: 行为标准权威指针

**Reason**: 该能力（skill 与 OpenSpec 能力名保持一致）重命名为 `and-local-governance`；采用声明与指针随之迁移。

**Migration**: 采用声明与指针迁移至新能力 `and-local-governance`（见本 change 的 `specs/and-local-governance/spec.md`）。

### Requirement: 合并能力采用声明

**Reason**: feature→master 自动合并职责移出（归 `and-integrate`）；原能力整体重命名为 `and-local-governance`。

**Migration**: 合并门禁与 feature→master 合并的采用声明由 `and-integrate` 的 spec 声明；环境看管的采用声明迁至 `and-local-governance`。
