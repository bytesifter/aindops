# 迭代三件套起草报告：deploy-entry-family

- 入口指纹：`entry_fingerprint` = branch `feature/deploy-entry-family` / worktree `.agents/worktrees/deploy-entry-family` / host Windows（DSH desktop）/ session `session-51102fb6-b3f9-4560-b1bb-206fd636d6d3`
- 起草时刻：2026-11-27
- 动作：`and-iteration-draft`（draft · 知识线 · 只读源码与 diff，产出草案）

## 一、输入解析结果

| 输入 | 来源 | 结果 |
|---|---|---|
| 迭代页脚 | `dev-notes/feature/2026.11.27-deploy-entry-family/README.md` | 批次 `2026.11.27`；change 清单 4 条；内容面 `code`；**无 `**分支**` 行**（声明制形态） |
| change 工件 | `openspec/changes/` 四份 | `prune-contract-ns`（7/8）、`align-entry-iteration-parse`（6/7）、`add-entry-prune-verb`（7/8）、`refresh-dev-notes-ledger`（6/6）；余项均为 4.2（目标机验证） |
| diff | `git diff master...HEAD` | 22 文件 +1034 / −32；行为面 = `deploy/deploy.sh`（+144 行级）、`deploy/tests/entry-contract.test.sh`（+161）、`dev-notes/README.md`、`norms/` 三件 |
| 既有三件套 | 迭代目录 | 起草前**均不存在**（无覆盖判定，无冲突） |

> 迭代目录与 README 由本轮人确认后新建（确认依据：用户以 `/and-iteration-draft` 重申执行；目录名与批次取派发日 `2026.11.27`，与台账承接行 `2026.11.27-deploy-entry-family` 一致，非机器发明）。

## 二、草案清单

| 文件 | 节（门禁读取的二级标题集合） | 需求/决策映射 |
|---|---|---|
| `requirements.md` | 需求清单 / 优先级 / 判据摘要 / 下游承接项 | R-1..R-7，逐条给可验收判据 |
| `design.md` | 背景与约束 / 决策摘要 / 关键取舍 / 下游承接项 | D1..D7，逐条含理由与否决备选 |
| `test-plan.md` | 覆盖取舍 / 分层表态 / 通过标准 | 覆盖取舍与三层通过标准已成文；**三行表态留空** |

需求与决策的对应：R-1↔D1·D2·D3（入口入参）、R-2↔D2（按名解析）、R-3↔D4（测试侧自清）、R-4↔D5（`--scope ns`）、R-5↔D6（`--scope images`）、R-6↔D6 的记账面、R-7↔D7（README）。

## 三、冲突 / 建议增补

- 无冲突：起草前三件套一个都不存在，按「缺失才创建」写入，未覆盖任何既有内容。
- 建议增补（**本轮未做，交人判**）：
  1. 迭代 README 现只有四行页脚，未写「承载 4 条 change 的任务完成度」——若希望 qualify 前一眼看到 `7/8 · 6/7 · 7/8 · 6/6`，可在正文补一行索引；目前完成度由各 change `tasks.md` 承担。
  2. `test-plan.md` 的「风险提示」列了一条**不阻断**观察项（并发契约轮下验活跃性守卫），若人不希望留观察项可直接删除该条。

## 四、待确认的三行（人唯一确认点）

`test-plan.md` 的 `test-stances` 三行**保持占位**（[禁止] 代选）。以下只是建议文本与依据，不入文件：

| 层 | 建议槽位（待确认） | 建议理由（供参考，未写入） |
|---|---|---|
| unit | （建议 `needed`） | 本轮行为改动全在入口脚本，离线契约组已给 R-1..R-5 判据（344 pass / 0 fail / 7 skip），成本低、信号直接 |
| systest | （建议 `needed`） | 改了 `norms/` 三件与新增取值键，`check_norms.py` 等共享套件的行为回归必须由目标机 ns 内共享 runner 承载入库 |
| e2e | （建议 `needed`） | R-1 的 `--iteration` 实跑与 `prune --scope ns|images` 的 dry-run 只有目标机有判定对象；另含部署域全动词演练 |

确认后由本 skill（或人）把三行写入 `test-plan.md`，报告补记确认人 / 时间。

## 五、未覆盖项与原因

| 项 | 原因 | 去向 |
|---|---|---|
| 三条 change 的 4.2（目标机实跑） | 本机无 `kubectl`、无 registry；在线层证据只能由目标机产出 | `and-feature-qualify` 的部署与验证义务段 |
| 镜像清单全集无项目声明键 | 规范 §三 未定义该键名与形状，本迭代 [禁止] 自造键名（decision D6 的取舍项） | master 侧台账登记（实施发现），另开 change |
| `dev-notes/README.md` 旧 `**分支**` 行存量 | 声明制规定「读入忽略、不回改」，本轮只改口径不迁存量 | 无（不回改） |
| F-153 的 `norms/` 三处恒等式残留 | 属 F-153 承接批，本轮只闭合 `dev-notes/README.md` 一处 | 台账 F-153 承接批 |
| 报告落点同日多迭代并列风险 | 台账 F-165 已登记、尚未修复；本轮当日无第二迭代起草，未触发 | 台账 F-165（`fix-iteration-draft-report-scope`） |

## 六、结论

四件 change 的工件已可翻译为齐备的三件套草案；除分层表态（人）与目标机验证（qualify）外，无阻塞项。下一步：人确认三行表态 → `and-feature-qualify`。
