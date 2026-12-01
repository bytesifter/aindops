# 迭代三件套起草报告：rename-aindops-surface

- **feat_dir**：`rename-aindops-surface`
- **迭代页脚**：`dev-notes/feature/2026.11.30-rename-aindops-surface/`（批次 `2026.11.30`；change 清单 `rename-aindops-surface`）
- **分支**：`dsh-b04e8bb3-1166`
- **change**：`openspec/changes/rename-aindops-surface/`
- **diff 范围**：`master...HEAD`（618 files，+5,847 / -3,812）
- **既有三件套**：requirements.md / design.md / test-plan.md 均存在 → 本次只做差异报告，未覆盖。

## 一、输入解析

| 输入 | 结果 |
|---|---|
| 迭代页脚 | 批次 / change 清单 / 分支均唯一解析；批次 2026.11.30 |
| change 工件 | proposal / design / tasks 可读；tasks 当前 20/21（4.5 推送待办） |
| diff | `master...HEAD` 覆盖 28 技能目录、CLI、docs/norms/deploy、.dsh、迭代产物 |
| 既有三件套 | 存在，按 §三 不覆盖；以下为「建议增补 / 冲突」 |

## 二、派生草案 vs 既有文件

### requirements.md

既有 R-1..R-5 与 proposal 的 What Changes / 风险映射一致，未发现缺失主需求。建议增补（非阻塞）：

- **R-4 判据补充**：`aind upgrade` 的「下一版移除」应作为验收判据写入 R-4 或 tasks 4.4 的通过标准，否则一次性命令会长期留存（design D4 已裁，requirements 未显式）。
- **R-3 判据补充**：`.andops-manifest.json` 旧读兼容（新 CLI 读旧写新）目前只在 design D3 与升级测试中；建议在 R-3 判据摘要加「旧清单可读、新清单可写」一条。

### design.md

既有 D1..D6 覆盖前缀 / 无别名 / 文件迁移 / upgrade / 先装新 CLI / 保留面；与 change design 对齐。建议增补：

- **D7 同批关系**：与 `restate-product-definition` 的同批覆盖关系（当前 change D4/D6 的 `and-*` / `.andops-manifest` 保留裁决被本 change 覆盖）在迭代 design 中未显式，建议补一行，便于 admit 时复核。
- **D4 一次性退役**：设计已写「下一版移除」，建议同时记录移除判据（`aind --help` 不再出现 upgrade）与责任人 / 版本。

### test-plan.md

**冲突（需人工处理）**：既有 `test-stances` 已预填 `unit=needed` / `systest=needed` / `e2e=not_needed` 及正式 reason。按 `references/draft-standards.md` §四，分层表态是人的唯一确认点，起草不得预填；本 skill 未改写，需人确认或修正后再由人落定。

建议增补：

- **R-3 证据**：现有 test-plan 未列 `.andops-manifest.json` 旧读兼容用例（`upgrade.test.mjs` 覆盖旧清单迁移，但未单列「旧清单可读」断言）；建议补一条。
- **R-3 主目录**：`~/.andops -> ~/.aindops` 的子集守恒 / 旧根删除未在 test-plan 覆盖取舍中显式；`migration-summary.log` 有实测，建议补一条 unit / 手工判据。
- **R-2 全局 CLI**：`aind --version` 0.4.0 与旧 `and` 不保留的验收未在覆盖取舍中写；建议补一行。
- **systest 范围**：test-plan 写「目标机复跑」但未列具体命令（`bash -n` / `entry-contract` 离线组）；建议写成可判定通过标准。

## 三、待确认的三行（不预填，仅槽位与建议理由）

```
unit      : <needed / not_needed>  — 建议理由：技能前缀 / CLI / 清单 / upgrade / checker 均可离线断言（npm test + 检查器套件）
systest   : <needed / not_needed>  — 建议理由：目标机 shell / 部署入口与目标项目迁移须真实机器复跑（本机无 bash/WSL）
e2e       : <needed / not_needed>  — 建议理由：CLI 改名与文件迁移不改部署运行时行为；e2e 全动词演练成本高于风险
```

**确认记录**：2026-11-30 用户确认「测试都要进行」；e2e `not_needed` → `needed`，unit / systest / e2e 全层执行。确认人：用户；时间：2026-11-30 19:30（Asia/Shanghai）。

## 四、未覆盖项与原因

- 目标项目业务脚本中的 `and ...` 调用点：只报告（`test-reports/old-command-refs.log`），不替改，交各仓 follow-up。
- `D:/code/andops` master 的 `.dsh`：linked worktree 非安装目标，待源合并后 `aind update` 收口。
- 协议 token `<!-- andops:pointer -->` / `<!-- andops:snapshot`：本 change 明确暂不改，故三件套不列改名判据。
- 目标机机制品（`/var/lib/andops`、Grafana `andops-*`、Job 句柄）：明确保留，不列迁移判据。
- systest 实际执行：本轮未在本机跑，证据待 qualify 在目标机补。

## 五、边界声明

本报告不改代码 / skills / norms / change 工件；不跑测试、不写 `test-reports/`、不评分、不登记台账。三件套覆盖需人显式确认后才可执行。
