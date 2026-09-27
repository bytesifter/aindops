## Context

动机见 `proposal.md`。现状：`validate-article` 的缓存只是 `SKILL.md` Step 1 的散文约定（`cache_key = sha256(...)`、缓存路径），无代码强制；`engine.py` 是纯解释器，不碰缓存。opencode 目录约定（实测，Windows 亦然）：配置 `~/.config/opencode`、缓存 `~/.cache/opencode`、数据 `~/.local/share/opencode`。下一个 JIT skill 即将开发，需共享实现。

## Goals / Non-Goals

**Goals:**

- 缓存命中/失效/写入由代码保证，不依赖 LLM 自觉
- 抽成 skill 无关的共享模块，第二/第三个 JIT skill 直接复用
- 缓存布局可扩展（按 skill 分子目录）、跨平台
- 部署产物自包含（skill 目录内即有可执行的 `cache.py`）

**Non-Goals:**

- 不给其他 skill 加 JIT（本变更只落 validate-article 的缓存）
- 不改 `engine.py`（解释器职责不变）
- 不改行为契约（`skip_specs`）

## Decisions

### 决策 1：B1——共享实现放 `_shared`，部署时拷入

- **选择**：仓库唯一权威 `skills/_shared/skill_cache.py`；各 skill 的 `sync.sh` 部署时把它 `cp` 成 `$DEST/cache.py`。仓库内测试直接 import `_shared` 的源。
- **理由**：单一权威不漂移；部署产物自包含、不跨目录 import；下一个 skill 零成本复用。
- **备选**：每 skill 各带一份（会漂移）；共享部署目录 + 跨目录 import（脆弱，且受 opencode 扫描影响）。均否决。

### 决策 2：缓存根 `~/.cache/opencode/skill-cache/<skill>/`

- **选择**：`${XDG_CACHE_HOME:-~/.cache}/opencode/skill-cache/<skill>/<key>.json`。
- **理由**：与 opencode 缓存约定一致（实测三平台都用 `~/.cache`）；按 skill 分子目录，扩展零迁移；cache 语义（可删、可再生）。
- **备选**：skill 目录内（被 sync --delete 清）；`~/.local/share`（是数据目录）；项目内（污染）。均否决。

### 决策 3：版本来源自动

- **选择**：`extractor_version = sha256(<skill>/SKILL.md)`；`isa_version = <skill>/engine.py 的 ISA_VERSION`（同目录存在时读取，否则留空）。
- **理由**：抽取指令或原语集一变自动失效，无需人工 bump；避免"改了抽取却复用旧缓存"。
- **备选**：显式常量（需人工记，易漏）。

### 决策 4：接口 `key` / `get` / `put`，skill 名自解析

- **选择**：
  - `get <规范文件...>`：命中→打印缓存 ruleset 路径、exit 0；未命中→打印 `MISS`、exit 1
  - `put <规范文件...> <ruleset.json>`：原子写入、打印路径
  - `key <规范文件...>`：调试用
  - skill 名 = `--skill <name>`，缺省取 `cache.py` 所在目录名（部署后即 skill 名）
- **理由**：调用方只给规范路径，不手工传 key（减少出错）。
- **备选**：显式传 key（易错）。否决。

### 决策 5：原子写与容错

- **选择**：先写 `<key>.json.tmp` 再 `os.replace`；条目 JSON 解析失败按未命中处理（不中断）。
- **理由**：避免半截缓存；损坏条目是派生数据，重生成即可。

### 决策 6：跨平台

- **选择**：只用标准库（`pathlib`/`hashlib`/`json`/`os.replace`）；路径 `$XDG_CACHE_HOME ?? ~/.cache`。
- **理由**：Linux/macOS/Windows 一致，无需平台命令；与 `sync.sh` 现有 `${XDG_CACHE_HOME:-$HOME/.cache}` 对齐。

### 决策 7：`skip_specs`

- **选择**：不建 spec delta（`skip_specs: true`）。
- **理由**：缓存行为契约已在 `refactor-validate-article-norm-driven` 声明；本变更是实现补全。

## Risks / Trade-offs

- [`SKILL.md` 哈希导致任何编辑清缓存] → 无害，仅重抽一次；换来"免人工记版本"。
- [部署副本与 `_shared` 源漂移] → `sync.sh` 每次覆盖；`test_cache.py` 可直接对源测。
- [缓存目录被外部清理] → 派生数据，自动重生成，不影响正确性。
- [同目录无 `engine.py` 时] → `isa_version` 留空，key 仍确定；提示补齐。

## Migration Plan

1. 新增 `_shared/skill_cache.py` + `test_cache.py`（先测试后实现）。
2. 改 `SKILL.md` Step 1 为 `cache.py get/put`。
3. 改 `sync.sh`（拷 `_shared/skill_cache.py` → `$DEST/cache.py`）。
4. 部署并验证：未命中→抽取→写入；再跑→命中跳过抽取；改规范→重抽。
5. 回滚：`git` 还原；缓存可弃。
