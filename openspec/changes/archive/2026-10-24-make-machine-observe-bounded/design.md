# Design

## Context

现状与约束（动机见 proposal.md 的 Why）：

- `observe.sh` 的 probe 在目标侧对每个对象执行 `szof`（`du -sh` 全子树扫描），保护集合含 `/var/lib/containerd`、`/var/lib/kubelet`、registry 数据目录等大子树；`observe-readonly` 套件只消费 `path` 字段，尺寸全部丢弃，且连扫两遍。
- 超时只有外层临场预算（300s / 900s / 1800s，散落在历轮执行记录），内层唯一有界命令是 registry catalog 的 `curl -m 5`；ssh 层仅 `ConnectTimeout=10`，连接建立后对端僵死会无限挂。
- 机器域值来源纪律：可迭代默认值唯一落点 `norms/agents-defaults.yaml` 的 `machine` 段，经 `AM_MACHINE_ENV_KEYS`（`common.sh`）转发到目标侧；脚本 [禁止] 自带兜底字面值（`align-machine-domain-value-flow` 先例）。
- GNU `timeout` 已是目标侧既有依赖（`netprep.lib.sh` / `addressing.lib.sh` 在用 `timeout 8`）。
- 测试证据口径：shell 套件按「1 套件 = 1 用例」计入，默认批量以 glob（`skills/*/tests/*.test.sh`）发现。

## Goals / Non-Goals

**Goals:**

- 观测调用时间上界化：默认模式每段有界（超时可累计可见）；投影模式秒级返回 path 集合。
- 失败可归因：段身份（哪个对象 / 哪条命令）+ 环境类失败分类（env_missing / env_unreachable），替代 rc=124 谜语。
- 只读性证明换轨：静态 allowlist 主证 + 动态双扫描降为显式激活的实证确认。
- `observe-readonly` 在默认批量回到秒级，unit 批量不再被环境探测绑架。

**Non-Goals:**

- 不改观测判定规则本身（域 / owner / 机制 / 可逆性判定不动，仍单源于 `floor.lib.sh`）。
- 不动 `AM_MACHINE_ENV_KEYS` 既有键集语义（只增不改）。
- 不引入新外部依赖；不做全仓套件 runner（后续 change）。

## Decisions

### D1 `--no-size` 以投影实现，JSON shape 不变

`--no-size` 下 `szof` 短路为空串，`size` 字段仍输出（空串），`--json` 顶层结构不变，另增 `meta`（mode / elapsed / truncated）。备选：新 JSON shape / 独立测试专用探测脚本——前者迫使消费者同步改，后者造成观测逻辑两处维护；投影让测试与交互式「只要候选清单」的会话场景共享同一条快路径。

### D2 段界走声明面转发链，缺键 fail-fast

新键 `observe_section_timeout`（秒）落 `agents-defaults.yaml` 的 `machine` 段「阈值与策略」小节 → `AM_MACHINE_ENV_KEYS` 增键转发 → 目标侧 payload `: "${OBSERVE_SECTION_TIMEOUT:?…}"` fail-fast（与 `CACHE_DIR` / `ANDOPS_HOME` 同形态）。`szof` 包 `timeout "${OBSERVE_SECTION_TIMEOUT}"`，超时输出 `?` 并累计 truncated；目标侧 `command -v timeout` 守卫，缺失时报 truncated 降级而非静默无界。备选：脚本内置默认值——违反「值来源唯一」纪律；不设界靠外层预算——即现状，治标。

### D3 ssh 死连检测进原语默认值

`AM_SSH_OPTS` 默认值追加 `-o ServerAliveInterval=5 -o ServerAliveCountMax=2`（`ssh.sh` 已有默认字面值先例 `ConnectTimeout=10`）。对 act / provision / check 全部消费者生效——死连快速失败是原语属性，不应只有观测享受。备选：observe 专用 opts——分叉两套 ssh 面，维护成本高于收益。

### D4 静态 allowlist 主证，射程与现行 deny-list 对齐

`observe-readonly` 静态腿：deny-list 保留，新增 allowlist——probe 内允许的命令头白名单（`du` / `awk` / `sed` / `grep` / `sort` / `printf` / `systemctl show|list-units` / `kubectl get` / `nerdctl images` / `buildctl du` / `git rev-parse|show-ref` / `curl -fsS` / `timeout` / `command` / `basename` / `case` 等）+ 库函数白名单（`fl_*` / `am_*` / `bl_*`，其只读性由各 lib 头部契约声明，如 floor-set「[禁止] 本库发任何写动作」）。射程 = `observe.sh` 模块文本（与现行静态检查同射程；`am_pipe_payload` 前置的 lib 函数定义不执行、不在射程，与现状一致）。负向用例：以临时副本注入写命令，断言测试转红。备选：传递闭包 allowlist——`floor.lib.sh` 同服务执行面（act 有写动作），闭包语义不成立；仅 deny-list——漏报面大（现状弱点）。

### D5 行为腿显式激活 + preflight 分类

行为腿由 `AM_TEST_OBSERVE_BEHAVIOR=1` 激活；未激活时输出 `SKIP 行为腿（显式激活）` 并仅跑静态腿，套件秒级绿。激活时顺序：`am_load_machine`（缺键 → `env_missing`）→ `am_ssh_reachable`（不可达 → `env_unreachable`，秒级）→ `--no-size` 双扫描比对 path 集合。报告口径不变（仍 15 套件 × 1 用例），无 skip 计数扰动。备选：拆物理目录 / 新测试层——动 `AGENTS-test` §二目录约定，代价大收益小；fast 后留默认批量——unit 层仍依赖真机，违 §1.4，换机 / 断网假红回归。

### D6 spec 不同步

行为规则变更只维护在 skill 内部 `references/`（§4.4），不改变采用声明范围枚举 → `skip_specs: true`（spec `Scenario: 行为标准变更不同步 spec`）。

## Risks / Trade-offs

- [allowlist 误放行未来新增的写命令] → deny-list 保留双保险；§4.4 写入「新观测命令 [必须] 同步申报 allowlist」纪律；机器域验收轮 [必须] 激活一次行为腿作动态兜底。
- [新键未注入使既有 observe 直调从「慢」转「红」] → 迁移注意写入 §4.4；`101.env` 与部署副本随本 change 同步补值；`machine-env-prefix` 测试守护键集；未注入失败按既有口径记「声明面纪律，非代码回归」。
- [`du` 段超时截断后尺寸失真（`?`）] → `?` 语义为「未测得」，§4.4 明示；排序 / 归因类消费者按 evidence 文本决策，`?` 明示优于无界等待。
- [行为腿长期无人激活，动态兜底空转] → §4.4 规定：机器域验收轮（provision / repair 后）[必须] 激活一次；观测模块被改动的迭代轮，测试计划 [必须] 声明激活。

## Migration Plan

1. 源仓库与 `.opencode/` 部署副本在同一 change 内同步（`check_skill_copy_sync` 守护），无先后窗口。
2. `agents-defaults.yaml` / `101.env` 补键与脚本改运同轮落地；旧行为无残留路径（直调缺键 = fail-fast，即刻可见，无静默漂移）。
3. 回滚 = revert 本 change 提交；无数据、无远端状态变更，可安全回退。

## Open Questions

（无）
