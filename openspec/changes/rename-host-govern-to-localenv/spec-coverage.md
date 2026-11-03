# 退役 spec 的内容归属核对（D4 / 任务 6.1）

**对象**：`openspec/specs/and-host-govern/spec.md`（25 条 requirement，由归档 change 误建）
**结论**：25 条全部能指到 skill 包内的权威承载点，**无法指认条目数 = 0**；核对后按 §六.9 退役该目录，不改为 `and-localenv-govern/spec.md`。

## 核对方法

逐条读 requirement 正文，到 `skills/and-localenv-govern/` 内找**规则正文**（不是同名标题），只接受三种承载点：

- `references/cleanup-standards.md` / `references/migration-standards.md`（skill 内部标准唯一权威）
- `SKILL.md`（skill 契约面：执行入口 / 入参 / 执行载体 / 停止纪律）
- `locations/*.tsv`（catalog 事实）

标题相同但语义不同不算覆盖；一处承载可服务多条 requirement。

## 逐条映射

| # | requirement | 承载点 |
|---|-------------|--------|
| 1 | 年龄门的全局默认与条目覆盖纪律 | `cleanup-standards.md` §4.1（含碰撞「全局与条目的分工纪律」） |
| 2 | 清理预算的双阶段语义 | `cleanup-standards.md` §5.2 |
| 3 | 主机治理的执行入口与触发边界 | `cleanup-standards.md` §一（执行入口 / 触发方式）+ `SKILL.md` §执行入口、§停止（平台不支持） |
| 4 | 动作轴与单次单一动作 | `cleanup-standards.md` §3.1 |
| 5 | 清理机制闭集 | `cleanup-standards.md` §2.1（五机制）+ §2.2（闭集外拒收） |
| 6 | 迁移机制闭集 | `migration-standards.md` §二 |
| 7 | 声明边界 | `cleanup-standards.md` §一（操作对象）+ §2.3（边界外 no-op） |
| 8 | catalog 条目属性与缺项 | `cleanup-standards.md` §2.2（八列属性）+ §2.3（目标不存在 no-op） |
| 9 | 年龄门与子树时间判据 | `cleanup-standards.md` §4.1 + §4.3（删前复验） |
| 10 | 系统域禁裸删、提权降级与高风险默认 | `cleanup-standards.md` §2.1（域 × 机制约束）+ §6.1 + §6.2 |
| 11 | deny-list 地板与单目标失败容错 | `cleanup-standards.md` §4.4 + §4.5 |
| 12 | 迁移三段式 | `migration-standards.md` §三（§3.1 预检 / §3.2 执行 / §3.3 对账） |
| 13 | 迁移回滚与系统目录禁区 | `migration-standards.md` §四 + §五 |
| 14 | 证据化运行 | `cleanup-standards.md` §7.1（四类产物 / 分节 / 失败留痕）；提交纪律属跨 skill 规则，归 `docs/user-guide/ops-skills-manual.md` §报告归属 |
| 15 | 自进化建议回路 | `cleanup-standards.md` §7.3（五类信号）+ §7.4（自进化护栏） |
| 16 | 参数解析链与档位 | `SKILL.md` §入参（解析链）+ `cleanup-standards.md` §4.2（report-only 只读） |
| 17 | agent 独跑准则 | `SKILL.md` §执行入口、§执行载体 + `cleanup-standards.md` §一 |
| 18 | 平台适配契约 | `cleanup-standards.md` §二 首段（新增 OS 只加适配器 + catalog）+ §2.3（机制在当前平台无实现） |
| 19 | 文件粒度清理机制（file-sweep） | `cleanup-standards.md` §2.1 + §3.2 |
| 20 | 文件粒度年龄判据与删前复验 | `cleanup-standards.md` §4.1 + §4.3 + §2.2（系统域声明 file-sweep 拒收） |
| 21 | 部分删除状态与文件计数 | `cleanup-standards.md` §4.5（状态表 + 三计数）+ §7.1 |
| 22 | 条目路径重叠去重 | `cleanup-standards.md` §4.6 |
| 23 | 只删文件不删目录与文件级失败继续 | `cleanup-standards.md` §2.1（file-sweep 定义）+ §4.5 |
| 24 | 有界遍历与文件数上限 | `cleanup-standards.md` §5.2 + §5.3 |
| 25 | 文件粒度清理的报告与账本 | `cleanup-standards.md` §7.1 + §7.2 |

## 本次核对补的缺口

| requirement | 缺口 | 补法 |
|-------------|------|------|
| 3 | 「用户输入驱动 / 禁止自动触发（无定时 / 开机自检）」只在旧 spec 与 SKILL.md 隐含，references 无明文 | `cleanup-standards.md` §一 新增「触发方式」条 |

（对应 `cleanup-standards.md` 版本 0.16。）

**最后更新**：2026-11-02
**版本**：1.0
