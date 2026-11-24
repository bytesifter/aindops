# 迭代：converge-fingerprint-exclude-face

## 迭代目标

把 2026-11-23 批次的 2 条台账项（F-93 P0 / F-79 P1）收口为**一个可合并分支**：指纹排除面记账面出树（`tasks.md` / `lifecycle.json` / 两本台账），排除面口径收敛为单一权威（`agents-defaults.yaml` `fingerprint.excludes`）并加规范-实现 parity 守卫。

**批次**：2026.11.23
**内容面**：code
**change 清单**：converge-fingerprint-exclude-face
**分支**：feature/converge-fingerprint-exclude-face

## 范围说明

- 本迭代改的是**门禁判定器的排除面口径**（`skills/_shared/worktree_merge_check.py` + `norms/agents-defaults.yaml` + `norms/AGENTS-test.md` §3.2），不是业务功能。
- 单 change 批次（F-93 + F-79 同一 change 承接）；迭代身份由本文件页脚声明承载。
- 前置事实：F-139 已交付 `fingerprint_scheme` 三态可比 + bootstrap 双指纹通道，本 change 是 gate-changing change（触碰门禁规则文件集），准出走 bootstrap 通道。

**最后更新**：2026-11-24
**版本**：0.1
