# unit测试证据 add-deploy-execution-read-face / cli

- 时间：2026-10-24 23:02:11
- 层：unit
- 应用：cli
- 分支：feature/add-deploy-execution-read-face
- 档位（profile）：delivery
- 代码指纹：d25a1156059c
- 标准版本：2.0

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 100 |
| 通过 | 100 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | — |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮：首轮

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| 规范化：BOM / CRLF / 尾随空白 / 尾部空行等价同哈希 | 通过 | — |
| legacy 判定：标题 / 仓库路径可变，额外正文或缺失正文不通过 | 通过 | — |
| render 模板无占位符且含标记 | 通过 | — |
| 分类：不存在时 create | 通过 | — |
| 分类：内容等价时 noop | 通过 | — |
| 分类：标记 + 哈希匹配时 refresh | 通过 | — |
| 分类：标记 + 哈希不匹配时 blocked 且保留旧哈希 | 通过 | — |
| 分类：标记但无哈希时 refresh | 通过 | — |
| 分类：legacy 指针 refresh，自定义内容 blocked | 通过 | — |
| 分类：--force-agents 放行 blocked | 通过 | — |
| 分类：源仓库 skip 且哈希为 null | 通过 | — |
| update all 报错并提示 --all | 通过 | — |
| init 拒绝批量 / dry-run / json / force-agents 参数 | 通过 | — |
| --include-worktrees 无 --all 报错 | 通过 | — |
| --skip-worktrees 已退役并提示替代参数 | 通过 | — |
| list / forget 拒绝 --no-register | 通过 | — |
| 未知参数与未知命令报错 | 通过 | — |
| 合法组合可用 | 通过 | — |
| -- 之后的 token 作为位置参数 | 通过 | — |
| forget 需要至少一个路径 | 通过 | — |
| 值参数缺值报错 | 通过 | — |
| 布尔参数不接受 = 值 | 通过 | — |
| 多余 positional 报错 | 通过 | — |
| help / version / 无命令 | 通过 | — |
| -y 等价 --yes | 通过 | — |
| usage 文案：--include-worktrees 与 linked worktree 语义 | 通过 | — |
| init 成功部署并登记，空源时种下全局源 | 通过 | — |
| init 用 ANDOPS_REPO 种源；--no-register 不登记也不种源 | 通过 | — |
| init 不覆盖已有全局源，并警告分歧 | 通过 | — |
| init 遇已有 AGENTS 中断且不登记 | 通过 | — |
| init 对已安装项目提示并继续；--no-register 不登记 | 通过 | — |
| init 遇损坏登记表在部署前失败 | 通过 | — |
| update 未安装报错；已装未登记自动登记；已登记保留 registeredAt | 通过 | — |
| update --no-register 不写登记表 | 通过 | — |
| update --dry-run 零写入且不创建 ANDOPS_HOME；JSON 可解析 | 通过 | — |
| update --json 非 dry-run 缺 --yes 报错；有 --yes 输出单一 JSON | 通过 | — |
| blocked AGENTS：非 strict 0 / strict 1；其他面仍更新；--force-agents 放行 | 通过 | — |
| 源解析：--repo > ANDOPS_REPO > 全局源；--repo 重钉，env / dry-run / no-register 不重钉 | 通过 | — |
| 脏源阻止 update；--allow-dirty-source 放行；源仓库自身豁免 | 通过 | — |
| update --all：只遍历登记项；missing / not-installed / linked worktree 被清理；strict 不失败 | 通过 | — |
| update --all --include-worktrees 纳入 worktree 并保留登记项 | 通过 | — |
| init / update 在 linked worktree 内拒绝且零写入 | 通过 | — |
| update --all --dry-run 默认跳过 worktree：零写入并报告候选与原因 | 通过 | — |
| update --all worktree 迁移幂等：第二次不再产生候选 | 通过 | — |
| update --all --no-register 不清理失效项 | 通过 | — |
| update --all --dry-run 不清理，只报告候选 | 通过 | — |
| update --all --repo 一次性覆盖不回写；--no-register 不写登记表 | 通过 | — |
| update --all 空登记表退出 0，且不扫描目录 | 通过 | — |
| update --all 全局源无效且未覆盖时整批报错 | 通过 | — |
| 全局源失效且未覆盖时单项目报错 | 通过 | — |
| 清理写入失败时不开始 apply 并退出 1 | 通过 | — |
| ANDOPS_HOME 不可写时在部署前失败 | 通过 | — |
| update --all 单项 apply 失败隔离，其他项继续 | 通过 | — |
| update --all 全局源脏时全部 blocked；--allow-dirty-source 放行 | 通过 | — |
| list 报告 ok / missing / not-installed，JSON 可解析且零写入 | 通过 | — |
| list 读 v1 按 v1 语义展示且不迁移 | 通过 | — |
| forget 移除登记但不删项目；重新 update 自动登记；--no-register 不登记 | 通过 | — |
| 单项目 update 取消后零写入 | 通过 | — |
| update --all 取消后零写入 | 通过 | — |
| update --all 仅清理项时也请求确认 | 通过 | — |
| init 对脏源仅警告并继续 | 通过 | — |
| 目标项目脏仅警告，不阻止 update | 通过 | — |
| list 对无效全局源给出警告 | 通过 | — |
| update all 不是正式写法；init 拒绝批量参数 | 通过 | — |
| 门禁：init 空源且源为 linked worktree 时报错，不部署不登记 | 通过 | — |
| 门禁：init --repo worktree --no-register 允许安装 | 通过 | — |
| 门禁：update --repo worktree 跳过写源但继续更新 | 通过 | — |
| unreachable：卷不可达的登记项保留且 --strict 退出 1 | 通过 | — |
| 登记表缺失 = 空登记，不创建目录，版本为 null | 通过 | — |
| v2 合法空登记与条目；未知字段被忽略 | 通过 | — |
| 非法 JSON / 非法版本 / 非法条目报错 | 通过 | — |
| v1 归一化：source 取第一条有效且非 worktree 的 repoRoot | 通过 | — |
| v1 无有效源时 source 为 null | 通过 | — |
| upsert 新增并保留 registeredAt，刷新 lastUpdatedAt / cliVersion，写 v2 | 通过 | — |
| 全局源写入三态：none / seed / pin | 通过 | — |
| touch / updateExistingOnly 只更新已有项，并支持源意图 | 通过 | — |
| remove 支持多项单次写、未匹配路径且不删项目文件 | 通过 | — |
| remove 未匹配时不创建登记表 | 通过 | — |
| 重复项按 lastUpdatedAt 保留较新者并警告 | 通过 | — |
| 路径规范化：相对路径转绝对、大小写比较键 | 通过 | — |
| ANDOPS_HOME 覆盖登记位置 | 通过 | — |
| 并发 upsert 不丢项 | 通过 | — |
| stale lock 自动回收 | 通过 | — |
| 原子写失败不留下临时文件 | 通过 | — |
| preflight 创建目录并可写 | 通过 | — |
| findInstall 按规范化路径查找 | 通过 | — |
| 已安装判定：manifest / 旧 command / 旧 skill；其余不算 | 通过 | — |
| linked worktree 检测：commondir / 普通 repo / submodule-like / 解析失败 | 通过 | — |
| init 写入标记 / 哈希 / manifest；已有 AGENTS 严格中断 | 通过 | — |
| plan 只读：前后目录树与 manifest 不变 | 通过 | — |
| apply 刷新 AGENTS / 新哈希；第二次 update 不变 | 通过 | — |
| blocked AGENTS 保留旧哈希；--force-agents 放行 | 通过 | — |
| AGENTS blocked 但其他面可写 → partial，并保留 AGENTS | 通过 | — |
| plan 后用户改 AGENTS：apply 降级 blocked | 通过 | — |
| prune 清理退役 command / skill / _shared 文件，不碰命名空间外 | 通过 | — |
| 声明面 backfill 与机器面 gitkeep | 通过 | — |
| 源仓库 init：AGENTS 跳过，manifest 哈希为 null | 通过 | — |
| 存在路径判定为 present | 通过 | — |
| 卷可达但目录不存在判定为 missing | 通过 | — |
| 卷根不存在判定为 unreachable | 通过 | — |

## 关键风险

- npm ci 于本 worktree 现装依赖后运行；tsc 构建随 test script 前置
