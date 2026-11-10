# 验证报告 2026.11.10-add-g3-reverify-guidance

- 时间：2026-11-10 16:26:22
- 分支：feature/add-g3-reverify-guidance
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md v2.6（结构权威 templates/qualify-report.md 2.0）
- 代码指纹：9b1f1e6bc4dfb3e1336d0b89ae3b49f58e8c4abe827467cd39276b6da95a4a7a

## 要点（先看这里）

- 本轮验证：全链绿——前置门禁四项全过，闭环 11 步全执行（步骤 9 按计划表态显式豁免），零阻塞；入场 G3 阻断（证据缺失）经本轮补课后复检 allowed=true。
- 证据：unit 层 2 个义务单位实测 pass（andops 338/338、cli 98 通过 + 2 跳过 + 0 失败）、静态检查 shell-syntax rc=0；systest / e2e 计划表态 `not_needed` 且理由非空 → 显式豁免；一致性核对可复核 CRITICAL 数 0。
- reverify 块首次实战：入场透传四字段（指纹 / 义务面 / 机器 101 / 落后 0）零手工转录，补课事实全取块内值；证据对齐后复检 `reverify=null`（放行面与阻断面双实测）。
- 需要你处理 / 异常：无。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_merge_check.py --dir . --change add-g3-reverify-guidance`：task_completeness 13/13，incomplete=0（`worktree_branch_changes.py` 同刻 1 change，verdict=complete） |
| 迭代解析 / 三件套齐备 | 迭代解析=ok；R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值（迭代 2026.11.10-add-g3-reverify-guidance，branch_binding status=ok count=1）；语义面链覆盖见下方 AI 判定 |
| 形态声明 / 复核结果 | 未声明（declared=null，review=not_declared，violations=[]） | 引擎 `pure_doc` 留痕；本轮改动含引擎代码与 skill 行为载体，本就不适用纯文档豁免 |
| 本地镜像同步 | 已同步（mirrored=0，removed=0） | `local_copy_sync.py` 幂等（4.1 镜像已随 `3988d03` 入库）；`check_skill_copy_sync.py` 0 处不一致 |

**reverify 透传留痕**（add-g3 交付物自证）：入场 G3 全判 `allowed=false`，拦点 = `unit/andops` 证据缺失（计划承诺未兑现）+ `checks/shell-syntax` 证据指纹过期（stale，重跑即愈）；引擎 `reverify` 块透传：`expected_fingerprint=9b1f1e6bc4dfb3e1336d0b89ae3b49f58e8c4abe827467cd39276b6da95a4a7a`、`needed_layers={"unit": ["andops", "cli"]}`、`machine_pointer="101"`、`master_ahead_commits=0`。本轮补课事实全部直接取块内值（零手工转录——指纹对齐目标、义务面两单位、目标机 101、落后 0 与实测一致）；证据对齐后同刻复检 `allowed=true`、`reverify=null`、`per_layer unit=pass`、`per_check shell-syntax=pass`、`reasons=[]`（块契约「阻断填充 / 放行 null」双面实测，设计 D2）。

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 进入时工作树干净，HEAD `2702ed0` 已固化本轮全部改动（apply 13 任务提交链 `ac02f33..2702ed0`），闭环过程无新增代码改动 |
| 2. 同步主干 | 执行 | `git merge master --no-edit`：Already up to date（HEAD...master = 11/0；落后 0 与入场 `reverify.master_ahead_commits` 一致） |
| 3. 冲突解决 | 不适用 | 零冲突（两 change 文件面不相交，apply 阶段 1.3 已实证） |
| 4. 一致性核对 | 执行 | openspec CLI 无原生 verify 子命令（`openspec --help` 确认仅 validate）→ 按 openspec-verify-change skill 流程只读核对：**可复核 CRITICAL 数：0**（Task Completion 13/13；spec 三项 Not applicable——skip_specs 显式跳过且 `validate --strict` rc=0；Design Adherence D1–D7 逐条 file:lines 对齐；Code Pattern 一致）。明细落 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `git push -u origin feature/add-g3-reverify-guidance`：origin 新建分支成功（tracking 设立，先推后拉使目标机可 fetch） |
| 6. 检出 | 执行 | 目标机 101（192.168.56.101）：base clone `~/.andops/repos/andops.git` 已存在 → `git fetch`（显式 refspec `+refs/heads/<分支>:refs/heads/<分支>`）→ `git worktree add ~/.andops/worktrees/andops/feature/add-g3-reverify-guidance`，HEAD `2702ed0` 与本地一致 |
| 7. 单元测试 | 执行 | 经入口 `deploy.sh test --layer unit --env test`：andops **pass**（338/338，failed 0 / errors 0）；cli **pass**（100 用例：98 通过 / 2 跳过 / 0 失败）；carrier=shared-runner，指纹 `9b1f1e6b…` |
| 8. 构建/部署 | 执行 | 经入口 `build` 幂等成功（零工作负载项目，零镜像产出）；`up` 确保 ns `andops-feature-add-g3-reverify-guidance`；另经入口 `test --layer static --app andops` → shell-syntax rc=0 |
| 9. 系统内 / 端到端 | 不适用 | 计划表态显式豁免（`not_needed` 且理由非空）：systest「无运行时多组件集成面改动——改动面为引擎输出块、skill 声明文本与装配副本镜像」、e2e「无用户可见端到端场景改动；master 集成验证归 admit 收口流程」；显式豁免不产生证据义务 |
| 10. 证据 | 执行 | `scp -r` 回传目标机迭代证据：`latest/unit/andops`（summary.json + report.md）、`latest/unit/cli`（同构）、`latest/checks/shell-syntax.json`，落 `dev-notes/feature/2026.11.10-add-g3-reverify-guidance/test-reports/`；三份证据 `code_fingerprint` = `9b1f1e6b…` 与入场 `reverify.expected_fingerprint` 完全一致（stale 自愈）；同刻 G3 复检 allowed=true、reverify=null（见 reverify 透传留痕） |
| 11. 提交并推送 | 执行 | 验证产物（unit 证据 + 静态检查证据 + consistency-report + qualify-report）提交后再次 `git push` |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 入场态 G3 阻断 | 全判 `allowed=false`（unit/andops 证据缺失 + shell-syntax 证据 stale） | verify-standards §五：证据缺失属本轮闭环补课对象（非用户决策点，重跑即愈）；`reverify` 块透传事实基座后按块内值补课，记账 + 继续 |
| 步骤 4 方法注记 | openspec CLI 无原生 verify 子命令（仅 `validate`），核对经 openspec-verify-change skill 流程只读完成 | verify-standards §六：核对对象是「change ↔ 代码」一致性，工具路径属实现细节；可复核 CRITICAL 数 0 判定不变 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.10-add-g3-reverify-guidance | 全覆盖 | 对齐 | R-1~R-6 每项均有 design D1–D7 决策锚承接（R-1↔D1/D2、R-2↔D4、R-3↔D5、R-4↔D3、R-5/R-6↔D7）；needed 层 = unit（表态段 `needed` 理由非空，systest / e2e `not_needed` 理由非空 = 显式豁免，格式符合 `AGENTS-test.md` §1.3）：R-1~R-4 直接锚 unit 通过标准（四字段断言 + 三态投影 + 降级边界，reverify 用例组 10 个先红后绿），R-5/R-6 以契约守卫与 docstring 人工核对作机器兜底；本轮实测：unit 338 passed（含 reverify 用例组）+ cli 98 通过 2 跳过、`check_skill_contracts.py` 0 命中、`check_skill_copy_sync.py` 0 不一致、`openspec validate --strict` rc=0、一致性核对 Design Adherence D1–D7 逐条对齐（`consistency-report.md` 留痕） |

## 图例

- <迭代> = 当前分支对应的迭代目录名（`dev-notes/feature/2026.11.10-add-g3-reverify-guidance/`）；<change> = 该分支携带的 change（add-g3-reverify-guidance）。
