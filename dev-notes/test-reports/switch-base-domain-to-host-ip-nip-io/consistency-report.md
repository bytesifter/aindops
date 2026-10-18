# change↔代码一致性核对报告 switch-base-domain-to-host-ip-nip-io

- 时间：2026-10-18
- 应用：andops
- 分支：`feature/switch-base-domain-to-host-ip-nip-io`
- 档位（profile）：delivery
- 标准版本：1.2
- 核对方式：openspec 自带 change 一致性核对能力（`openspec-verify-change`；`openspec --help` 无 `verify` 子命令，故按其 skill 步骤只读执行）
- 性质：只读（未修改代码或 change 产物）；**不作为** `and-feature-admit` 合并门禁输入

## 结论

**可复核 CRITICAL 数：0**

## 核对对象

本步**重取**当前 worktree 携带的 change（口径 `_shared/worktree_branch_changes.py`）：

| change | 三态 | 任务 |
|--------|------|------|
| `switch-base-domain-to-host-ip-nip-io` | `complete`（source: branch） | 13/13 |

## Verification Report: switch-base-domain-to-host-ip-nip-io

### Summary

| Dimension | Status |
|-----------|--------|
| Completeness | 13/13 tasks；1 ADDED requirement（0 REMOVED / 0 RENAMED） |
| Correctness | 1/1 requirement 覆盖；3/3 scenario 覆盖 |
| Coherence | 5/5 design 决策遵循；代码模式无不一致 |

### Completeness

- **Task Completion**：`taskTrackingConfigured: true`；`progress = 13/13`，无不可读跟踪文件 → 通过。
- **Spec Coverage**：delta spec 含 `## ADDED Requirements` 1 条（`外部入口基域名的自指一致性`）→ 有可核对需求，非空集。
- **Requirement Implementation Mapping**（ADDED 1/1）：

| 需求 | 实现证据 | 判定 |
|------|----------|------|
| 外部入口基域名的自指一致性 | `skills/and-machine-manage/scripts/lib/addressing.lib.sh:27`（`addressing_bound_address` 取前导点分 IPv4）、`:44-49`（`addressing_require_base_domain` 失配即非零 + 双值原因 + 不写 advisory） | 已实现，与「打头即比对 `HOST`」的口径一致 |
| 供给侧同样非零 | `skills/and-machine-manage/scripts/provision/configure-addressing.sh:16`（`addressing_require_base_domain … || die`）、`:70`（`addressing_ready … || die`） | 已实现 |
| 就绪侧同样非零 | `skills/and-machine-manage/scripts/lib/addressing.lib.sh:135`（`addressing_ready` 首行调用守卫） | 已实现（供给与读面同一前置，一处生效） |

- **Scenario Coverage**（3/3）：

| Scenario | 覆盖证据 | 判定 |
|----------|----------|------|
| 地址型基域名与 HOST 一致 | `skills/and-machine-manage/tests/addressing.test.sh:92` | 覆盖（断言 rc=0 放行） |
| 地址型基域名与 HOST 失配 | `addressing.test.sh:95-100`（rc / 双值 / 不含 advisory 三合一断言）；真机复现见 `integration-report.md` 3.4 | 覆盖 |
| 非地址形态基域名不适用 | `addressing.test.sh` 第 (1) 组「合法 -> 守卫放行」（`BASE_DOMAIN=m101.lo`） | 覆盖 |

### Coherence

- **Design Adherence**（5/5）：

| 决策 | 实现证据 | 判定 |
|------|----------|------|
| D1 取 `<HOST>.nip.io` | `.opencode/machines/101.env:31` | 遵循 |
| D2 保留 dnsmasq 但降级为离线镜像 | `configure-addressing.sh` 未改动，仍在 `check.sh` 的读面判据内（配置就位），解析结果仍 advisory | 遵循 |
| D3 守卫放在声明守卫层且硬失败 | `addressing.lib.sh:44-49`（返回 1、写 stderr、无 advisory 通道） | 遵循 |
| D4 比对对象是 `HOST` | `addressing.lib.sh:45`（与 `${HOST}` 比对，非 `ip addr` 全集） | 遵循 |
| D5 迁移靠既有幂等 | 无迁移脚本；`addressing_in_sync` 内容比对未改 | 遵循 |

- **Code Pattern Consistency**：新增函数沿用 `addressing_*` 命名与「注释 + 函数头签名注释」风格；测试新增组沿用既有 `(n) 主题` + `t` 断言结构；头注释同步更新。无不一致。

## Findings

### CRITICAL

（无）

### WARNING

（无）

### SUGGESTION

1. **design 的判定正则比实现窄**（`openspec/changes/switch-base-domain-to-host-ip-nip-io/design.md:61` 写 `^([0-9]{1,3}\.){3}[0-9]{1,3}\.`，要求第 4 段后必有点；实现 `skills/and-machine-manage/scripts/lib/addressing.lib.sh:28` 为 `(\.|$)`，即「基域名恰好是裸点分 IPv4」也纳入一致性判定）。
   证据强度：**有位置证据**（可直接复核）。判定：实现是设计意图的**超集**（裸 IP 形态同样「编码了目标机地址」），不违反 requirement 文本，故非 CRITICAL。
   建议：把 design 正则改为 `(\.|$)`，或显式写明「裸 IP 形态」是否纳入范围，使设计文本与实现一致。

2. **`tasks.md` 的验收计数与实际断言数不符**（`openspec/changes/switch-base-domain-to-host-ip-nip-io/tasks.md:12` 写「用例数由 27 增至 29」；`skills/and-machine-manage/tests/addressing.test.sh` 的实际 `t` 断言数为基线 31 → 当前 33，历史报告的 27 属口径差）。
   证据强度：**有位置证据**（可直接复核）。判定：验收行为（新增 2 条用例、失配三项断言）已达成，仅数字口径不准，故非 CRITICAL。
   建议：归档前把该任务的计数改为「31 → 33（`t` 断言口径）」，避免后续读者按 29 复核。

## Final Assessment

No critical issues found. 2 suggestion(s) to consider. 全部检查（Completeness / Correctness / Coherence）均已执行、无跳过项；可复核 CRITICAL 数 0，不触发准出停下（`references/verify-standards.md` §七.5）。
