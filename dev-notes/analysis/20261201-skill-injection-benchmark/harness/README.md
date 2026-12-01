# harness：注入策略基准

一次性分析工具，不是产品能力。设计权威见
`openspec/changes/add-injection-policy-benchmark/design.md`。

## 前置条件

- DSH 已安装（本机 `0.2.2-rc.5`），`dsh` 在 PATH；
- openspec CLI `1.14.3`，`openspec` 在 PATH；
- Python 3.12 + `zstandard`、`pyyaml`；
- headless 凭据 patch：headless profile 默认禁用 credentials，必须由本机 desktop
  profile 派生一个 local patch（含内网地址，**不入库**）。

```powershell
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/driver.py --derive-patch
```

生成 `BENCH_ROOT/headless.patch.local.yml`。默认 `BENCH_ROOT=D:\code\andops-bench`，
可用环境变量 `BENCH_ROOT` 或 `--bench-root` 覆盖。

## 目录

```text
BENCH_ROOT/
├── headless.patch.local.yml     # 本机凭据 patch（不入库）
└── runs/<run_id>/
    ├── repo/                    # taskq 夹具副本 + .dsh/skills + git 基线
    ├── turns/turn-01.jsonl ...  # headless --json 流
    ├── session/                 # session.v4.jsonl.zstd 副本
    ├── artifacts/               # explore 期越界写入证据
    └── meta.json
```

仓内只写 `data/manifest.jsonl`（指针面）与 `data/*.csv`。

## 命令

```powershell
# 自检（2 轮，约 1 分钟）
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/self_test.py --patch D:\code\andops-bench\headless.patch.local.yml

# 单测
python -m pytest dev-notes/analysis/20261201-skill-injection-benchmark/harness/test_harness.py -q

# 计划预览，不执行
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/driver.py --arm B --rep 1 --dry-run

# pilot（不入主矩阵，独立 BENCH_ROOT）
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/driver.py --arm B --rep 1 --run-id P-B-01 --bench-root D:\code\andops-bench\pilot

# 主矩阵（预注册顺序 A-01、B-01、B-02、A-02、A-03、B-03）
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/driver.py --arm A --rep 1 --run-id A-01
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/driver.py --arm B --rep 1 --run-id B-01
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/driver.py --arm B --rep 2 --run-id B-02
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/driver.py --arm A --rep 2 --run-id A-02
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/driver.py --arm A --rep 3 --run-id A-03
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/driver.py --arm B --rep 3 --run-id B-03

# 分析
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/analyze.py
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/replay.py
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/behavior.py

# 盲评包（样本匿名、私有映射落 BENCH_ROOT/blind-mapping.json）
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/quality_packet.py
```

## 安全

- `headless.patch.local.yml` 含内网 baseURL，**禁止入库**；仓内示例用占位符。
- 不复制、不打印 `~/.dsh/.credentials.yaml`。
- 运行沙箱 `workspace-write` + `--approval-policy never`，agent 只能在夹具内写；
  区外写入会被拒，记入 `artifacts/` 与 `meta.json`。
