# 迭代技术方案（2026.11.11 close-async-evidence）

- 分支：feature/close-async-evidence
- 批次：2026.11.11

## 背景与约束

- 异步动词族已落地：容器只写事实（rc.txt / junit），Job `Complete` 只表达「命令跑完」，不表达用例通过。
- G3 只认 `latest/<层>/<单位>/summary.json`；缺 `summary.json` 即整层 `missing`，结构性阻断。
- 证据与判定分离：`status` 由收集方派生，容器不写判定；证据须绑定 `code_fingerprint`。
- 既有规范：`norms/AGENTS-deploy.md` §三、`norms/AGENTS-test.md` §3.2；本迭代不改证据落点与三态语义。

## 决策摘要

| 编号 | 决策 | 覆盖 |
|------|------|------|
| D1 | `test --collect` 调 `derive_verdict` 派生双文件；句柄 `fp8` 指纹校验；`latest/` 只留双文件、原始件归档 `runs/` | R-1 R-4 |
| D2 | `wait` 终态读域内 `rc.txt`，JSON 增 `runner_rc`；`0` 仅当 Complete 且未见失败事实 | R-2 |
| D3 | e2e 环境解析链 + 步骤数组传参；保留 `--env` 不删 | R-3 |
| D4 | 五关抽为唯一判定函数；单单位只看本 Job 事实，失败聚合只影响动词退出码 | R-4 |
| D5 | 规范 / README / skill 只做指针同步，判定正文仍归 `AGENTS-test.md` §3.2 | R-1..R-4 |

## 关键取舍

- wait 退出码语义升级属 BREAKING（接受：消费方从「Job 完成」改为「证据口径」）。
- collect 拒绝指纹不符（代价：取证窗口必须冻结树；换树即重跑）。
- 不修 F-19 迁面残留：systest 的既存红按实际结果记账，本迭代未豁免。
- 判定唯一实现优先于「两处各自可读」：宁可抽函数也不允许同步与 collect 各写一套五关。

## 下游承接项

- 继承 AndOps 规范的下游项目：其 `deploy` 入口需同步 `wait` / `collect` 语义。
- 是否 BREAKING：是。
- 归属下游 change：各下游项目自建（未立）。
