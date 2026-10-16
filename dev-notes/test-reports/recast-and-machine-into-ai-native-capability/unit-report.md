# 单元层测试报告 —— recast-and-machine-into-ai-native-capability

> 对象：`skills/and-machine/`（本 change 新增/改动的 lib / observe / act / provision 脚本 + tests）。
> 说明：交付物为 **bash 脚本 + 规范/skill 文本**，无传统"单元测试套件"；本层记录**本地、零基础设施**的确定性校验。
> 编排机：Windows（Git Bash）；目标机：Ubuntu 26.04。
> 日期：2026-10-16。

## 用例与结果

| 项 | 方法 | 用例数 | 通过 | 失败 |
|----|------|-------|------|------|
| 脚本语法 | `bash -n` 逐文件（`skills/and-machine/**`） | 26 | 26 | 0 |
| 不变量地板 | `tests/floor.test.sh`（G1–G6 判定） | 13 | 13 | 0 |
| 不变量属性 | `tests/invariants.test.sh`（P1 应用制品不可碰 / P2 组件数据禁 fs / P3 git·他人不可碰 / P4 不可逆不自动 / P5 留痕） | 11 | 11 | 0 |
| 观测只读性 | `tests/observe-readonly.test.sh`（静态无变更动词 + 两次对象集合一致） | 2 | 2 | 0 |
| 供给 DAG | `tests/provision-dag.test.sh`（拓扑序满足全部 `pre`；含环/悬空被拒） | 3 | 3 | 0 |
| 契约校验 | `openspec validate recast-and-machine-into-ai-native-capability --strict` | 1 | 1 | 0 |
| 副本同步 | `and update --yes` 后 `diff -rq skills/and-machine .opencode/skills/and-machine` | 1 | 1（IDENTICAL） | 0 |

**合计：用例 57，通过 57，失败：0。**

## 覆盖率

- **脚本语法覆盖**：`skills/and-machine/**` 26/26（100%）。
- **判定逻辑覆盖**：地板（G1–G6）、域函数、DAG 拓扑/环检测、供给能力枚举均有确定性用例。
- **运行时行为**：不在单元层（见系统内 / e2e 层）。

## 关键风险

1. **[中] Windows CRLF**：本机 `core.autocrlf=true` 检出为 CRLF，直接管道目标机 bash 会触发 `$'\r'`——已在 `lib/ssh.sh` 注入点剥 `\r`（本 change 改动），使观测/执行在 Windows 编排下可用。
2. **[低] 断言风格**：地板的 `fl_guard` 以 `printf` 文本输出判定，测试按字符串前缀断言（稳定、可读）。
3. **[低] 目标机差异**：单元测试在 Git Bash 完成；真机为 Ubuntu 26.04 / bash 5.x。

**最后更新**：2026-10-16 ｜ **版本**：1.0
