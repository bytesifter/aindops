# 维护者指南

## 1. 定位与读者

- **本文**：面向 **AINDops 维护者**的扩展指南——加环、加对象、加 mode、加契约、改 docs。
- **读者**：skill / 规范 / CLI 维护者。
- **不覆盖**：系统模型见 [`../architecture/system-model.md`](../architecture/system-model.md)；扩展与兼容见 [`../architecture/compatibility.md`](../architecture/compatibility.md)；mode schema 见 [`../technical/mode-system/README.md`](../technical/mode-system/README.md)。

## 2. 加环

1. 在 [`../reference/loops.md`](../reference/loops.md) 加一节：目的 / 触发 / 对象 / 负责 / 门 / 处置 / 证据 / 终态 / 接口 / 现状。
2. 在 `system-model.md` 的五环表、环间接口表登记。
3. 在 `contracts/loop.md` 登记八字段与状态。
4. 跑 `check_docs.py` 与 `openspec validate`。

## 3. 加对象

1. 在 [`../reference/objects.md`](../reference/objects.md) 加对象分节：对象 / 状态链 / owner / 门 / 证据。
2. 明确 `lifetime`（ephemeral / durable / released）与 `owner`（repo / host / machine）。
3. 在 `contracts/lifecycle-object.md` 登记终态处置；权威仍是 `skills/_shared/references/lifecycle-object-contract.md`。
4. 跑 `check_contracts.py` 与 `check_docs.py`。

## 4. 加 mode

1. 在 `SKILL.md` 执行入口段加 `**模式**` 表（id / 类型 / 环 / 线 / 路径 / 终态 / 门 / 契约）。
2. flow 必须有终态 + 门；capability 无门；环是归属字段，不是第三类。
3. 跑 `check_skill_contracts.py`（mode_issues；环字段为 1.3 目标，待 checker 后续补齐）。

## 5. 加契约

1. 在 `skills/_shared/references/` 加契约，头 `#` + 权威 + 边界 + 元数据。
2. 在 `docs/reference/contracts/` 加投影页，并在 `contracts/README.md` 登记。
3. 在 `check_contracts.py` 的 `CONTRACTS` / `METADATA_REQUIRED` 登记。
4. 跑 `check_contracts.py`。

## 6. 改 docs

- 一文件一主题；6 类文档模型；不复制规则；旧代由 git 历史保留。
- 先改地图 `docs/README.md`，再改正文；顶层只三篇（charter / system-model / compatibility），细节下沉参考层。
- 身份句不用标签化词（如“原生 / 驱动 / 覆盖一切”）；抽象名词必须可指认；闭环必须八字段；事实与判断分离。
- 跑 `check_docs.py`。

**最后更新**：2026-11-30
**版本**：1.3.0
**相关文件**：[../architecture/system-model.md](../architecture/system-model.md)、[../reference/loops.md](../reference/loops.md)、[../reference/objects.md](../reference/objects.md)、[../reference/contracts/loop.md](../reference/contracts/loop.md)
