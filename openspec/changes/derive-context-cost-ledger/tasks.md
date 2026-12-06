# Tasks

> 口径依据：`proposal.md`（为什么做）与 `design.md`（怎么做，决策 D1–D8）。本表只列实现与验证；`iteration_metrics.py` 零改动（design D7）。

## 1. 共享读取器 `dsh_session_log.py`

- [ ] 1.1 先写测试夹具构造器 `skills/_shared/tests/_session_fixtures.py`（或同文件内 helper）：可生成多 zstd 帧、截断尾帧、未知版本、父子链、分叉副本的 `session.v4.jsonl.zstd`，并写 `test_dsh_session_log.py` 的首批断言（首帧元数据、逐行读取、身份键、父链）。验证：`python -m pytest skills/_shared/tests/test_dsh_session_log.py -q` 首次运行出现失败（红），且失败原因是实现缺失而非夹具错误。
- [ ] 1.2 实现 `skills/_shared/dsh_session_log.py` 的读取面：目录发现复用 `dsh_source.project_session_dirs` / `session_dirs`；`iter_rows` 用 `ZstdDecompressor().stream_reader(..., read_across_frames=True)` + `io.BufferedReader` 逐行解码，按 `time > cutoff` 早停；逐源状态 `ok / tail-incomplete / decode-error / format-unknown / empty` 与已解行数入返回值。验证：1.1 用例转绿；`python -c "import sys; sys.path.insert(0,'skills/_shared'); import dsh_session_log; print(dsh_session_log.__doc__)"` 可加载。
- [ ] 1.3 实现 `row_identity`（assistant message id / user message id / tool call id / tool result toolCallId）、`session_chain`（父链、根会话、`parent-unknown`、`cycle`）与 `source_identity`（`sizeBytes / mtimeNs / sha256`）。验证：`python -m pytest skills/_shared/tests/test_dsh_session_log.py -q` 全绿，含成环与缺父两类断言；`grep -rn --include="*.py" --exclude-dir=tests "import zstandard" skills/_shared` 仅命中 `dsh_source.py` 与 `dsh_session_log.py`。

## 2. 成本账 `context_cost_ledger.py`

- [ ] 2.1 先写合成夹具与测试 `skills/_shared/tests/test_context_cost_ledger.py`：父会话 + 子会话 + 分叉副本 + 复制事件，断言三列合计、唯一调用数、`native` / `inherited` / `rollup`、每轮 / 每 step 行、miss 占比与上下文 / 次。验证：`python -m pytest skills/_shared/tests/test_context_cost_ledger.py -q` 首次运行出现失败（红）。
- [ ] 2.2 实现采集与聚合：`assistant/message.usage` 三列、`totalTokens` 不变量、`cacheWriteTokens` 入 `aux`、`usage-shape-drift` 告警；按会话 / turn / `(turn, step)` 聚合，`calls = 0` 时派生指标输出 `null`。验证：2.1 中聚合断言转绿；`python -m pytest skills/_shared/tests/test_context_cost_ledger.py -q`。
- [ ] 2.3 实现跨会话去重与归属：按 D3 身份键计数一次，最早 `createdAt` 归属（并列按 session id），`origin-missing` / `ambiguous` / `parent-unknown` / `cycle` 入账；分叉与子会话的复制量只进 `inherited`。验证：2.1 中去重断言转绿，新增用例覆盖「最早会话缺失」与「createdAt 并列」；`python -m pytest skills/_shared/tests/test_context_cost_ledger.py -q`。
- [ ] 2.4 实现新注入字节：`user/message.data` 的 UTF-8 JSON 字节按 `source.kind` 分桶 + `tool/result` content 文本字节，均按身份键去重，`system/message` 不入 V0 口径。验证：测试断言各类字节与复制剔除数；`python -m pytest skills/_shared/tests/test_context_cost_ledger.py -k injection -q`。
- [ ] 2.5 实现 ledger JSON（`context-cost-ledger/v0`）与 canonical digest：`scope / cutoff / parser / sources / skipped / totals / dedupe / perSession / perTurn / perStep / digest`；`--out` 自动建父目录、临时文件 + 原子 rename，已存在拒绝、`--force` 覆盖；摘要排除 `generatedAt`、路径、耗时、源 size/hash/mtime。验证：同输入连跑两次，`sha256` 对 `digest` 逐字节相等；`python -c "import json;d=json.load(open('<out>'));print(sorted(d))"` 字段齐全。
- [ ] 2.6 实现 `--verify` 三态与退出码：`verified` 0（append-only 源变化只报 `driftSources`）/ `mismatch` 1 / `unavailable` 5；另 `--strict` 有跳过源或零源退出 3、解码依赖不可用退出 4、参数用法退出 2。验证：测试覆盖四类用例（同一输入 verified、篡改 totals mismatch、删源 unavailable、`--strict` 跳过态）；`python skills/_shared/context_cost_ledger.py --verify <out>` 实测退出码为 0。
- [ ] 2.7 实现 `--until`（ISO 8601 或默认运行时刻，落 `untilMs` + 带时区 ISO）、`--repo`、`--home`、`--sessions-dir`、`--session`（可重复）与无 `--out` 时 stdout 输出；验证：`python skills/_shared/context_cost_ledger.py --help` 列出全部参数；固定 `--until` 的两次运行 digest 相等，且把 `--until` 提前一分钟后行数严格减少。

## 3. V0 基线与报告

- [ ] 3.1 冻结 V0 快照：`python skills/_shared/context_cost_ledger.py --repo . --until <实现日 T 时刻+08:00> --strict --out dev-notes/analysis/20261205-context-cost-ledger/ledger.json`；记录源数量、`digest` 与 `--verify` 结果。验证：命令退出 0、`sources[]` 全 `ok`，`python skills/_shared/context_cost_ledger.py --verify dev-notes/analysis/20261205-context-cost-ledger/ledger.json` 退出 0。
- [ ] 3.2 写 `dev-notes/analysis/20261205-context-cost-ledger/report.md`：§1 口径与数据源（三列、去重、cutoff、字节→token 标注）、§2 总量基线（调用 / 三列 / 上下文读 / miss 占比 / 上下文 / 次 / 新注入字节分桶 / 复制占比）、§3 根会话表、§4 判决（含被证伪项：旧 `b04e8bb3` 不可复算、分叉不去重会放大、`system/message` 未入 V0）、§5 复算命令与退出码。验证：`grep -n "被证伪\|不可复算\|system/message\|禁止第二套 zstd 解码"` 在报告中命中；§2 每个数字与 `ledger.json` 的 `totals` 对拍一致（用 `python -c` 读取 JSON 比对并留痕）。
- [ ] 3.3 与 `dev-notes/analysis/20261130-token-cost-anatomy/README.md` 做比例对照：只比 cacheRead 占比 / miss 占比量级，显式写「时点不同、口径已加去重、不可逐数对齐」。验证：报告中含该限定句，且引用旧报告路径可打开；不出现把旧 125.2M 写成 V0 基线的数字。
- [ ] 3.4 报告「与 D-46 分工」小节：读取器与身份键共用、D-46 指标不在本 change、读取器只允许加性扩展。验证：`grep -n "D-46\|dsh_session_log\|加性扩展"` 命中；与 `design.md` D6 逐条一致（人工核对并留一句结论）。

## 4. 镜像同步与回归

- [ ] 4.1 同步运行期副本：`python skills/_shared/local_copy_sync.py`；验证：`python skills/_shared/tests/check_skill_copy_sync.py .` 退出 0，且 `skills/_shared/{dsh_session_log,context_cost_ledger}.py` 与 `.dsh/skills/_shared/` 同名文件 SHA256 相等。
- [ ] 4.2 新增用例全量：`python -m pytest skills/_shared/tests/test_dsh_session_log.py skills/_shared/tests/test_context_cost_ledger.py -q`。验证：全部通过、0 skipped（宿主 Python 3.12 + `zstandard` 0.25.0 可用；若缺依赖，先按退出码 4 语义排查，不允许 skip 掩盖）。
- [ ] 4.3 共享套件回归：`python -m pytest skills/_shared/tests -q`。验证：全绿、0 failed；若存在既有红项，记录改动前基线并以「无新增失败」为准。
- [ ] 4.4 体系守卫：`python skills/_shared/tests/check_norms.py .`、`python skills/_shared/tests/check_skill_contracts.py`、`python skills/_shared/tests/check_stray_files.py .`。验证：三条命令均退出 0（`check_norms` errors=0；新增文件不被判为 stray）。

## 5. 收口与范围核对

- [ ] 5.1 范围核对：`git status --short` / `git diff --stat` 只出现 `skills/_shared/dsh_session_log.py`、`skills/_shared/context_cost_ledger.py`、`skills/_shared/tests/`（两个测试文件 + 夹具 helper）、`.dsh/skills/_shared/` 镜像、`dev-notes/analysis/20261205-context-cost-ledger/`；`iteration_metrics.py` 与 `openspec/specs/` 无改动。验证：两条命令输出逐项对照上述清单，无额外路径。
- [ ] 5.2 change 校验：`openspec validate derive-context-cost-ledger` 与 `openspec status --change derive-context-cost-ledger --json`。验证：validate 报 valid（`skip_specs: true` 被识别、无零 delta 报错），status 三件套 `done`、`specs` 为 `skipped`。
- [ ] 5.3 复算终检：实现侧最后再跑一次 `python skills/_shared/context_cost_ledger.py --verify dev-notes/analysis/20261205-context-cost-ledger/ledger.json`。验证：退出 0 或仅 `driftSources`（append-only 增长），无 `mismatch` / `unavailable`；结果写入报告或迭代测试证据。

## Workflow follow-up

- 本 change 的归档、D-44 台账关闭与准入由 `aind-feature-admit` 在准出后统一处理；本任务表不重复归档动作。
- D-46（`derive-loop-ops-metrics`）在本 change 之后实施（迭代 README），按 `design.md` D6 的接口消费 `dsh_session_log.py`；其 skill 命中 / 载体 / change / 台账吞吐指标不在本 change 内实现。
