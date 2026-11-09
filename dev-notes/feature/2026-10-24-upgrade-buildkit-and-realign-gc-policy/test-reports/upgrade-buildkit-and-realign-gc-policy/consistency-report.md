# change↔代码一致性核对报告：feature/upgrade-buildkit-and-realign-gc-policy

- 核对时刻：2026-10-24 14:4x CST
- 核对人/器：AI（openspec-verify-change 能力，逐 change 喂入）
- 核对对象：当前 worktree 携带的 3 个 change（口径：命名 ∪ diff ∪ 未提交）
- **结论字段：可复核 CRITICAL 数：0**

## 总判定

| change | 完成度 | 一致性判定 | 可复核 CRITICAL |
|--------|--------|-----------|-----------------|
| add-local-copy-sync | 10/10 | 一致（D1–D4 全部落地：共享脚本形态、口径一致测试、verify-standards 前置同步步、I5 回写） | 0 |
| add-modality-guard-and-spec-version-sync | 13/13 | 一致（I4/I5 并入契约守卫、词表统一同源 check_norms #14、对齐行等值比较、残余缝隙显式接受） | 0 |
| upgrade-buildkit-and-realign-gc-policy | 23/23 | 一致（D1–D6 全部落地；D3 有实施期补充，见下） | 0 |

## 各 change 要点

### add-local-copy-sync

- 实现与 design 一致：`skills/_shared/local_copy_sync.py`（自举断言 / 单向镜像 / 幂等 / only_dst 清除）；`test_local_copy_sync.py` 4 用例含 walk 口径一致性锚定；checker 修复句分场景；§五 分场景条款。
- 无偏差。

### add-modality-guard-and-spec-version-sync

- 实现与 design 一致：I4（`\b(SHALL NOT|SHALL|MUST NOT|MUST)\b` 同源正则 + md 侧 fence/行内代码豁免 + `_shared/tests/` 豁免）与 I5（对齐版本等值比较 + requirement 数触发 + 占位跳过清单）均并入 `check_skill_contracts.py`；13 处存量改写；规范 §四/§五/§五-对齐版本条落地。
- 无偏差。

### upgrade-buildkit-and-realign-gc-policy

- D1 判据非侵入 ✓（判据报告，全程只读；1.3 后备重启按三态判不适用）
- D2 版本由判据分支 ✓（A 成立 → v0.33.1；决策链见判据报告 §三）
- D3 策略随版本重校 ✓ **＋实施期补充**（design.md D3 已补记）：现场实证策略文件从未被 daemon 读取（unit 无 `--config`），已显式补 `--config=/etc/buildkit/buildkitd.toml` 并实测削峰 14.49GB → 9.32GB ≤ 上限——此为 design 文本之外的实施涌现决策，已回写 design.md D3「实施期补充」
- D4 原生指标 ✓（无第三方 exporter；面板供给生成；§4.4 classic buckets 决策）
- D5 缓存兼容一等风险 ✓（自然实验 + 回滚演练双向可读）
- D6 空闲窗口 ✓（5 次重启均先复核空闲；1 次非计划 crash loop ~3 分钟留痕）

## finding 明细（均无位置证据 / 非阻断）

- WARNING（无位置证据）：upgrade-buildkit 的 design.md D3 原文本未预见配置加载链问题——**已在核对同时回写 design.md「实施期补充」**，视为已消解。
- SUGGESTION（无位置证据）：机器域 3 个 shell 套件（invariants / observe-readonly / provision-dag）在声明面完整注入下 rc=0，但注入形态依赖调用方手工合成 env（43 键）——建议未来由 CLI/脚本固化「声明面 → env」合成器（另立事项，不属本核对 CRITICAL）。

## 判定依据

- 依 verify-standards §三：仅「带 `<file>:<lines>` 证据的 CRITICAL」触发停下；本核对**无可复核 CRITICAL**。
- 档位（profile）：delivery。
