# change↔代码一致性核对报告 extend-machine-observability-and-cpu-cap

- 时间：2026-10-18 17:19:04
- 应用：andops
- 分支：feature/extend-machine-observability-and-cpu-cap（提交 f390ca7）
- 档位（profile）：delivery
- 标准版本：references/verify-standards.md 1.7
- 核对能力：openspec 自带 change 一致性核对（`openspec-verify-change`；只读，未改任何代码或 change 产物）
- **[禁止] 作为 `and-feature-admit` 合并门禁（G3）输入**；G3 只消费三份分层报告

## 结论

**可复核 CRITICAL 数：0**

（判定口径：仅**引用了具体 `<file>:<lines>` 证据的 CRITICAL** 判为停下；本核对无此类 finding。档位 `delivery` 下按此口径判定，未放宽。）

## 核对对象（本步重取，不复用前置门禁快照）

`worktree_branch_changes.py --dir <worktree> --base master` → 携带 1 个 change：

| change | status | 来源 |
|--------|--------|------|
| `extend-machine-observability-and-cpu-cap` | complete（24/24） | branch |

> `upgrade-buildkit-and-realign-gc-policy` 在 master 与本分支**同内容**（无 diff、未被分支名命中、无未提交改动），不属本分支携带的 change，故不在核对范围。

## 逐 change 结果

### 1. `extend-machine-observability-and-cpu-cap`

| 检查 | 结果 | 依据 |
|------|------|------|
| Task Completion | **通过** | 24/24（`openspec instructions apply` progress；`worktree_merge_check.py --completeness-only` 亦为 `complete`） |
| Spec Coverage / Requirement Implementation Mapping / Scenario Coverage | **不适用** | `.openspec.yaml` 声明 `skip_specs: true`（行为标准 + 供给实现类变更，不动采用声明范围枚举）；`openspec validate` 通过（仅 1 条 INFO：`skip_specs` 生效、零 delta） |
| Design Adherence | **通过** | D1 containerd 自证指标为 L3 主来源 + 缺口由 D6 补（`skills/and-machine-manage/scripts/provision/configure-runtime.sh:166-176`；`configure-monitor.sh:144-224`）；D2 仅回环（`configure-runtime.sh:28-30` 的声明面注入 + 回环映射；目标机实测外部 1338 / 5002 不可达，见 unit-report §2.1 / §2.2）；D3 面板以 heredoc 生成、固定 uid/title（`configure-monitor.sh:353-421`），8/8 表达式非空；D4 两层上限由 oneshot 落 `/buildkit/cpu.max`（`configure-buildkit.sh:69-72,112-151`），实测 3.75 核 / `nr_throttled` +293；D5 `ensure-monitor` 前置改真依赖（`scripts/provision/capabilities.tsv:14`）；D6 15s 采样 + textfile + `.tmp` 子目录原子替换（`configure-monitor.sh:134-224`）——**逐条有落点** |
| Code Pattern Consistency | **通过** | 新增脚本沿仓内体例：单元一律 heredoc 覆盖写、`log` / `die` 统一出口、`${X:?}` 声明面强校验、注释用 `[必须] / [禁止]` 标模态；新测试沿用自包含 `*.test.sh`；`.opencode/` 副本由 `check_skill_sync` 守护（0 处不一致） |

## Findings

### CRITICAL（0）

无。

### WARNING（0）

无。

### SUGGESTION（2）

| # | 发现 | 判定依据 | 建议 |
|---|------|----------|------|
| S1 | 供给完成日志打印 `Grafana: … admin/admin`，但脚本**从未设置**该口令（目标机实际口令不同），会误导自动化与人 | `skills/and-machine-manage/scripts/provision/configure-monitor.sh:669` | 改为只打印地址，口令由声明面 / 运维给定；或显式标注「口令请自行设置」 |
| S2 | 每次 `configure-monitor` 供给都 `rm -rf /var/lib/prometheus`，监控历史不跨供给保留（供给后 `rate()` 面板约 1 分钟为空） | `skills/and-machine-manage/scripts/provision/configure-monitor.sh:80` | 单独裁决是否保留 TSDB（`[1/9] 清理历史残留` 只清可再生对象，TSDB 严格说是可再生但代价高） |

> 两条均为**既有行为**（非本 change 引入），不影响本 change 判据；S1 已在 unit-report「关键风险」留痕。

## 核对期间发现并已修订的陈述矛盾（透明留痕）

以下两处在核对**执行前**发现并已修订，故不出现在 finding 清单里，但保留记录以免读者以为核对遗漏：

| 位置 | 原文（与实测相反） | 修订后 |
|------|--------------------|--------|
| `openspec/changes/extend-machine-observability-and-cpu-cap/design.md:94` | 限额是否在咬由 `container_cpu_nr_throttled_total` 给出 | 改由 `/buildkit/cpu.stat` 的 `nr_throttled` / `throttled_usec`；并注明 `container_*` 不含 executor（3.1 / 7.3 实测） |
| `skills/and-machine-manage/scripts/provision/configure-monitor.sh:153` | 「临时文件以 `.` 开头，textfile collector 会跳过」 | 实测 collector **会读**点开头文件；实现已改 `.tmp/` 子目录（同文件 158-161 行），注释随实现更正 |

## 核对后变更（不涉及本 change 的需求 / 设计）

- 测试健壮性修复：`skills/and-machine-manage/tests/provision-dag.test.sh:64` 由「`provision.sh --plan | grep -q`」改为「命令替换后匹配」——原写法在 `set -o pipefail` 下会因 `grep -q` 提前退出触发 `SIGPIPE(141)`，造成偶发假红（复跑 30 次 30/30 通过作反证）。仅改测试断言，不改被测行为。
- 该变更在核对执行之后发生，不改变上表任何检查的结论。

## 最终判定

No critical issues or warnings. 2 suggestion(s) to consider. Ready for archive (with noted improvements).
