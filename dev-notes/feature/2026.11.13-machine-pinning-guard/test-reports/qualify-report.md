# 验证报告 feature/machine-pinning-guard

- 时间：2026-11-13 21:45:00（重验轮更新 2026-11-14 09:20）
- 分支：feature/machine-pinning-guard
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md v2.8
- 代码指纹：c3db35a9（合并 master 后重收证据，全部同源）

## 要点（先看这里）

- 本轮验证：重验轮全绿——合并 master（`63519835`）后重收证据（指纹 `c3db35a9`），门禁 allowed=true（reasons/notes 全空），assess allow findings=0。
- 证据：unit/andops 424/424 + unit/cli 117（115 passed + 2 skip）+ systest/andops 29/29 + static pass，全部指纹 `c3db35a9`；e2e 计划表态显式豁免（无证据义务）。
- 需要你处理 / 异常：无目标塌；重验轮 4 条事实记账（F-38 复发 / 资源争用复发 / 认领行残留清理 / 指纹更替），首轮 3 条偏差记账仍有效。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete ×2 | add-machine-pinning-guard 6/6、align-machine-active-format 4/4（`--completeness-only` 三态均 complete） |
| 迭代解析 / 三件套齐备 | 迭代=2026.11.13-machine-pinning-guard；R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 ok（判据 AGENTS-docs.md §1.8） |
| 形态声明 / 复核结果 | 未声明（非纯文档） | 本轮含引擎脚本与测试代码，不构成纯文档豁免 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` 镜像 9 文件 → `.dsh/skills`（验证的 skill = 本轮改的 skill） |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | §九 机器声明面入参口径；解析时间 2026-11-13 21:40（check pass 于该机） |
| 机器名硬编码自查 | 豁免(指针主题) | `machine_pinning`：items=[]，exempted=[add-machine-pinning-guard, align-machine-active-format]（change 名含 machine——指针主题豁免，判据 §九 三态口径；advisory 非阻断） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 游离态 → `feature/machine-pinning-guard`，commit 8815ae5b + 31ccc770 |
| 2. 同步主干 | 执行 | `merge master`：Already up to date（基点即最新 master 230dc6e0） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 两 change 均可复核 CRITICAL 数：0（见 `consistency-report.md`） |
| 5. 推送 | 执行 | push -u origin 成功（31ccc770 → 远端同 SHA；后随修复 b47b0556） |
| 6. 检出 | 执行 | skill 直驱目标机 git：base fetch + worktree add（HEAD=31ccc77，后 ff 至 b47b0556） |
| 7. 单元测试 | 执行 | `test --layer unit --async` 双 Job（python 423/423 + node 112）全 pass 收证 |
| 8. 构建/部署 | 执行 | build 幂等零镜像 + up 幂等 ns `andops-feature-machine-pinning-guard`；warm 不适用（入口未暴露） |
| 9. 系统内 / 端到端 | 执行 / 不适用 | systest 28/28 pass 收证；e2e 计划表态显式豁免（not_needed 理由非空，无证据义务） |
| 10. 证据 | 执行 | latest/unit/andops + unit/cli + systest/andops + checks/shell-syntax.json，均指纹 ce391d78 |
| 11. 提交并推送 | 执行 | 验证产物（证据 + 报告）提交推送 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | <summary timing（terminal_elapsed）> | 240 | <—> | 无 |
| systest | <summary timing> | <deploy.stage_target_seconds> | <—> | 无 |
| static | <—> | <—> | <—> | <—> |
| e2e | — | — | — | 表态豁免，未执行 |

<数据源 = 各层 `summary.json` 的 `timing` / `parallelism` 字段；建议列只记事实性建议。>

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7 unit（首轮） | 首轮提交 runner_rc=1：`test_check_verification_pipeline` 2 例 fail——本轮给 assessment-standards 新增 `./norms/` 引用使其首次进入契约检查器引用图，缺「引用基准」声明 | 修复（补声明行）后重提交重跑：426 passed 全绿，新指纹 ce391d78 证据取代首轮（失败现场已由 collect 收证归档 runs/） |
| 步骤 9 systest | systest 提交先于 build/up（偏序 unit<build<up<systest 的提交顺序偏差） | 共享 runner 载体不依赖构建产物（零工作负载），入口自行幂等确保 ns；build/up 后补齐执行，结果 pass——记偏差非阻断 |
| 步骤 6-8 | 执行机 `exec-env.local.env` 未声明 `POSIX_SHELL`（首次驱动入口时 `bash` 解析到 WSL 报错） | 以 git 附带 bash（`Git\bin\bash.exe`）承载 POSIX 面——属 git 工具面非本机装链；[建议] 本机声明 exec-env（见实施发现） |

## 重验轮（2026-11-14，合并 master 后）

| 项 | 事实 |
|----|------|
| 背因 | 准入收口 20261113-233740 判本分支「未合并」：F-27（21:34 进 master）扩指纹排除面致旧证据（ce391d78）全失效；本轮合并 master（`63519835`，含 55+ 提交）后旧证据与新算法下现算值双重不匹配 |
| 新指纹 | `c3db35a9`（合并后树，新算法）；`master_ahead=0` |
| F-38 复发 | 目标机 worktree `merge --ff-only` 首次静默未生效（HEAD 停在 b47b055，ff 输出被 tail 截断未显 error）——未跟踪 `latest/` 挡 checkout 路径；清除后 ff 生效（HEAD=4491877 复核确认） |
| 资源争用复发 | unit/andops 与 unit/cli + systest 并行时 runner rc 缺失（rc.txt 未产出，cases=null，形态同 myagent 记录的单节点并发争用）；单独重跑即 pass 424/424 |
| 认领行残留 | 首轮 scp 快照带入 3 个 `.handle` 已清（本分支 commit）；旧句柄 Job 经删认领行 → 入口孤儿清扫清场 |
| 重收证 | unit/andops 424/424 + unit/cli 117（115+2skip）+ systest 29/29 + static shell-syntax rc=0，全部指纹 `c3db35a9`；judge **allowed=true**（reasons/notes 全空）、assess **allow findings=0** |
| 环境快照 | 101（解析自 `.dsh/machines/active`，2026-11-14 09:18 复核） |

## 内容面审计（and-norm-audit）

- 路由依据：迭代页脚 `**内容面**：mixed` → norm 面 [必须] 调 `and-norm-audit`（code 面由 pytest 确定性覆盖）。
- 确定性面：`check_norms.py`（规范一致性检查器，根 `AGENTS.md` §六 声明）——`summary: {errors: 0, warnings: 0}, findings: 0`。
- 语义面（范围 = 本轮 `AGENTS-deploy.md` §九 两处立法与关联随包文件，八维度逐项）：①归属未变 ②交叉引用（文件内锚 §七① 存在）③无重复定义（skill 均指针消费）④内部一致（格式条文与解析器行为一致）⑤可执行（机械信号 + 语义判定双层）⑥元数据 v4.8 ⑦模态方括号无夹杂 ⑧无过时引用——全部通过。
- 结论：**通过**；完整报告口径内联本节（审计范围为迭代内容面，非全体系审计）。

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-machine-pinning-guard | R-1 → D1-D4 → unit（pytest 面判据）+ systest（shell 回归面）；R-2 → D5 → unit（machine_pointer 用例） | 对齐 | R-1 三通道落点（norms/引擎/随包）与 D1-D4 一一对应；R-2 与 D5 对应；needed 层通过标准在 test-plan 通过标准节先于执行锁定，实测全绿 |

## 实施发现 + 去向

| 发现 | 去向 |
|------|------|
| 执行机 `exec-env.local.env` 未声明 `POSIX_SHELL`（首次跑入口解析到 WSL bash 报「未安装发行版」） | `暂缓(下次本机 and-env-ready 诊断轮)`——属执行机个人环境声明（§九 执行机个人），非本 change 交付范围 |
| `unit/cli` 存在 2 个 skip 用例（存量） | `暂缓(台账准入轮评审)`——非本轮改动引入，CLI 套件既有 skip |

## 图例

- 短把手：<迭代> = `dev-notes/feature/2026.11.13-machine-pinning-guard/`；<change> = 该分支携带的 change（add-machine-pinning-guard、align-machine-active-format）。

**最后更新**：2026-11-13
**版本**：1.0
