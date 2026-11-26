# 规范体系审计（内容面 = norm · 范围收敛至本轮改动面）

- 审计载体：`and-norm-audit`（本轮范围收敛：7 份规范正文 / 契约 + `norms/agents-defaults.yaml` 新增 2 键）
- 机械面：`python skills/_shared/tests/check_norms.py .` → rc=0（0 errors / 11 warnings；warnings 全为 `norm-ref-direction` advisory，与 master 基线**同数同类**——本轮插入行使其行号平移，未新增条目）
- 判据：八维度（归属与加载 / 交叉引用 / 边界与重复 / 内部一致性 / 可执行性 / 元数据 / 语言政策 / 时效性），元规则 = 根 `AGENTS.md` §六

| 维度 | 结论 | 证据 / 说明 |
|---|---|---|
| 归属与加载 | pass | 改动全部落在既有文件正文，未新增文件、未改 `类型` 声明（core 四份 `契约`、flow 两份 `标准` / 一份 `规范正文`），与 §二 路由表一致；`agents-defaults.yaml` 属取值面，键值加注释指向语义权威 |
| 交叉引用 | pass | 新增引用均带 `§` 锚：`norms/core/AGENTS-project.md` §5.2（实存「临时文件管理」）、`./norms/core/report-contract.md` §五、`./norms/core/reclaim-contract.md` §三；`check_norms` 死引用 / 锚解析 / 章号 0 命中 |
| 边界与重复 | pass | 判据正文各归一处：`EV_ROOT` 合法性只在 `evidence-contract.md`；`blocked-shell` 子因定义只在 `reclaim-contract.md`；`is_master` 排除只在 `governance-standards.md`，`discard-standards.md` 写「按排除规则回退」纯指针；`check_report_schema` 的判据在 `report-contract.md` §五，两个消费侧只写调用点并明示「不复述判据」 |
| 内部一致性 | pass | `safety-redlines.md` 判据① 两档探针与同节「忽略文件必须逐件取证」自洽（目录级不成立即退文件级，不产生「目录无证据」误保留）；`reclaim-contract.md` 明确 `blocked-shell` 是「失败」态子因而非第五态，与同表 `path` 三取值不冲突 |
| 可执行性 | 待确认 | 两处边界形态正文未明示（见下「待人工确认区」①②）；其余规则均可机械判（命令 + 阈值 + 判据键齐备） |
| 元数据 | pass | 7 份文件「最后更新 / 版本」字段齐全、无重复行；本轮编辑未刷新两字段，与仓内既有实践一致（master `c2827f45` 改动 `safety-redlines.md` 后仍为 2026-11-20 / 2.4）→ 非不合规 |
| 语言政策 | pass | 新增正文全简体中文；技术术语保留英文（`EV_ROOT` / `pod` / `Job` / `stale` / `blocked-shell`）；模态标记统一用 `[必须]` / `[禁止]`，`check_norms` 的 `norm-bold-modal` / `norm-shall-must` / `norm-en-emphasis` 0 命中 |
| 时效性 | pass | 新增命令与键值均指向现存实现：`check_report_schema.py`、`worktree_shell_clean.py`、`deploy.tmp_reclaim_age_days`、`deploy.reclaim_stale_grace_seconds`（`deploy/deploy.sh` 已消费，缺键有兜底） |

## 待人工确认区

| 维度 | 位置 | 事实 | 存疑理由 |
|---|---|---|---|
| ⑤ 可执行性 | `norms/flow/AGENTS-deploy.md` §3.2（stale 判据） | 判据式为 `now > startTime + activeDeadlineSeconds + deploy.reclaim_stale_grace_seconds`，未覆盖 Job 未设 `activeDeadlineSeconds` 的形态 | 语义·存疑：实现侧按「不可算 deadline → 拒收」fail-closed 处理，正文未明示该缺省方向（记 `blocked` 还是拒收）；不影响本轮验收（离线用例只覆盖有 deadline 的 stale 样本） |
| ② 交叉引用 | `norms/flow/*` 与 `norms/core/*` 的路径基址 | 本轮新增链接沿用了所在文件的既有写法（flow 文件内写 `./norms/core/...`，即仓根基址），与部分文件的 `../core/...` 层内基址并存 | 语义·存疑：基址统一性是既有仓级问题（Q3，约 200 条链接只在 skill 副本落点可解析），已列为本迭代待登记项、交 master 侧与 F-169 同族处理；本轮不扩大范围 |

## 结论

- **pass（7 通过 / 1 待确认）**，findings 0 条可复核；2 条待人工确认均为正文边界形态，不影响本轮准出（均已在准出报告「待登记清单」列去向）。
- 范围说明：本轮为改动面收敛审计（与 `2026.11.19-skill-independence` 等同口径），未做全仓八维度深审；全仓审计仍由 `and-norm-audit` 单独触发。

**最后更新**：2026-11-26
**版本**：0.1
