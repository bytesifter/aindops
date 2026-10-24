# Proposal

## Why

机器域只读观测（`observe`）的耗时与失败形态已实际阻断验证闭环：同一 `observe-readonly` 套件实测从 283s 漂移到 643.8s 再到约 26 分钟，批量外层预算被迫逐轮追涨（300s → 900s → 1800s），master 基线 unit 全程 18 分钟中该套件占比过半；20261023 轮更出现单跑约 26 分钟且第二次观测空输出转红。根因有三：

1. **成本错配**：套件只消费 `path` 集合，观测却为每个对象做 `du -sh` 全子树扫描（且连扫两遍），尺寸全被丢弃；观测成本还是机器状态的单调函数——目标机构建缓存膨胀（`upgrade-buildkit-and-realign-gc-policy` 现场证据：22.29GB、GC 零回收）正在持续恶化它。
2. **界只在外**：内层无任何超时（ssh 仅 `ConnectTimeout=10`，`du` / `buildctl` / `git` 全裸），失败只剩外层谜语 rc=124；环境键缺失时「缺键秒挂」产生假红。`./norms/AGENTS-test.md` §1.4 早已要求「基础设施缺失时显式跳过或快速失败、[禁止] 无限等待 / 挂死」——本 change 使实现与规范对齐。
3. **只读性证明错位**：动态双扫描证的是「这两分钟共享机没别人动」（历史首跑 FAIL 即并发写者噪声），而「脚本不发写动作」这一代码属性应由静态证明承载。

## What Changes

- `observe.sh` 新增 **`--no-size` 投影模式**：跳过全部尺寸采集，`--json` shape 不变（`size` 字段输出空串）；默认模式语义不变（带尺寸），但**每段尺寸采集有界**——超时记 `?` 并计入 truncated 标记，`--json` 附 meta（mode / elapsed / truncated 段清单）。
- **观测段界值走声明面**：`norms/agents-defaults.yaml` 的 `machine` 段新增 `observe_section_timeout`，经 `AM_MACHINE_ENV_KEYS` 转发链到达目标侧；payload 侧缺键即 fail-fast（与 `CACHE_DIR` 等键同形态）。
- **ssh 原语默认增加死连检测**（`ServerAliveInterval` / `ServerAliveCountMax`）：连接建立后对端僵死可在秒级判死，不再无限挂。
- **`observe-readonly` 测试证明换轨**：静态腿升级为**只读 allowlist 主证**（现有 deny-list 保留）；行为腿改为**显式激活**（`AM_TEST_OBSERVE_BEHAVIOR=1`），激活时先 preflight（声明键齐备 + 目标机可达，秒级失败并带分类原因：env_missing / env_unreachable），再以 `--no-size` 双扫描比对 path 集合；默认批量只跑静态腿，套件回到秒级。
- `references/machine-standards.md` §4.4 观测面契约同步更新（有界 / 投影 / 证明策略 / 行为腿激活），并同步 `.opencode/` 部署副本。

**非目标（Non-goals）**：

- 不做全仓 shell 套件统一 runner（env 注入 / 套件预算 / rc→证据分类的制度化）——独立后续 change。
- 不做构建缓存回收与 GC 修复——归 `upgrade-buildkit-and-realign-gc-policy`。
- 不改观测结果的消费方（tidy / discard / 会话交互流程）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无）本次是**观测能力的实现形态有界化与其测试证明策略换轨**：不改变 `and-machine-manage` 采用声明的范围枚举（观测仍是以写地点全集为锚的只读分析），按 `openspec/specs/and-machine-manage/spec.md` 的 `Scenario: 行为标准变更不同步 spec`，本变更 SHALL NOT 产生 spec delta；`.openspec.yaml` 声明 `skip_specs: true`。

## Impact

- **改动面**：`skills/and-machine-manage/{scripts/observe/observe.sh, scripts/machine.sh, scripts/lib/ssh.sh, scripts/lib/common.sh, scripts/lib/floor-set.sh, references/machine-standards.md, tests/observe-readonly.test.sh, tests/machine-env-prefix.test.sh}`、`norms/agents-defaults.yaml`（`machine` 段新键）、`.opencode/machines/101.env`（补值）；源仓库改动须同步部署副本 `.opencode/skills/and-machine-manage/`（`check_skill_copy_sync` 守护）。
- **调用方契约变更**：机器声明面新增必注入键——未注入新键的 observe 直调将从「慢」变「缺键 fail-fast」，属声明面键集纪律的既有形态（`align-machine-domain-value-flow` 先例），由 `machine-env-prefix` 测试守护键集。
- **上游引用**：行为权威 = `skills/and-machine-manage/references/machine-standards.md` §4.4；规范依据 = `./norms/AGENTS-test.md` §1.4；本仓无独立架构 / 技术方案层（声明缺位已说明，与 `upgrade-buildkit-and-realign-gc-policy` 同口径）。
- **观测消费者受益**：AI 会话交互式观测从「可能无界等待」变为「有界 + truncated 可见」；`--no-size` 为其提供秒级候选清单路径。
