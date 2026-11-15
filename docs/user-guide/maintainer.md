# 维护者指南

## 1. 定位与读者

- **本文**：面向**AndOps 维护者**的扩展指南——加线、加 mode、加契约、改 docs。
- **读者**：skill / 规范 / CLI 维护者。
- **不覆盖**：系统模型见 `../architecture/system-model.md`；mode schema 见 `../technical/mode-system.md`。

## 2. 加线

1. 在 `docs/architecture/lines/` 加线契约：对象 / 状态 / owner / 门 / 证据 / 缝。
2. 在 `system-model.md` 加线 + 缝。
3. 在 `reference/mode-matrix.md` 登记 mode。
4. 跑 `check_docs.py` + `check_skill_contracts.py` + `check_lifecycle_object_list.py`。

## 3. 加 mode

1. 在 `SKILL.md` 执行入口段加 `**模式**` 表（id / 类型 / 线 / 路径 / 终态 / 门 / 契约）。
2. flow 必须有终态 + 门；capability 无门。
3. 跑 `check_skill_contracts.py`（mode_issues）。

## 4. 加契约

1. 在 `skills/_shared/references/` 加契约，头 `#` + 权威 + 边界 + 元数据。
2. 在 `docs/architecture/contracts/` 加投影页。
3. 在 `check_contracts.py` 的 `CONTRACTS` / `METADATA_REQUIRED` 登记。
4. 跑 `check_contracts.py`。

## 5. 改 docs

- 一文件一主题；6 类模型；不复制规则；1.x 以 tag `v1.1` 保留。
- 改地图 `docs/README.md`；跑 `check_docs.py`。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[../architecture/system-model.md](../architecture/system-model.md)、[../technical/mode-system.md](../technical/mode-system.md)
