# 迭代技术方案：2026.11.14 add-dsh-state-reader

- 分支：feature/add-dsh-state-reader
- 批次：2026.11.14

## 背景与约束

- 既有治理面一审是 `opencode db` 的 `project` / `session_v2` / `worktree` 三表；`inventory-contract` 已定义「端点 → 回退链 → 统一 JSON → `source_reasons`」。
- DSH 会话真源在 `~/.dsh/sessions/<mangled-cwd>/`，有 `session-<id>/` 与 subagent `<id>/` 双形态；投影在 `session_projcache/sessions/` 同样双形态；归档态在 `workspace.json` 的 `global.archivedSessionIds`。
- 工作树与分支是 git 事实，不是宿主事实；本项目部署域为零工作负载入口，`env: auto`。
- 不做任何会话删除 / 归档写动作；DSH 无 CLI 等价。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 接既有源链，不新建宿主抽象层 | 契约已能承载多源 + 记因，新增接口层是重复机制 | 否决 `StateAdapter` 接口 + 每宿主实现类：第三宿主形态未知，接口把未知压成错误抽象 |
| D2 | 四对象映射：项目 / 会话 / 归档 / 工作树；工作树拉出宿主读取器 | 工作树跨宿主零成本，DSH 源只需覆盖项目与会话 | 否决把 worktree 也做成宿主表：两套真源会漂移 |
| D3 | 闲置取会话文件 mtime，输出 `idle_source` | 追加写更新文件 mtime，目录 mtime 只随条目增删变，会退化为创建时刻 | 否决目录 mtime；否决解压尾帧（代价大且无必要） |
| D4 | 项目锚点 = mangled 目录名 + 首帧 / 投影 cwd 校验 | 目录名是 cwd 投影，可能碰撞；cwd 可验证，碰撞可 fail-closed | 否决只认目录名（碰撞静默取第一个） |
| D5 | 保留 `feature/` 前缀，DSH 建树后补 `git switch -c` | 放宽前缀会出现两种合法方言，`feat_dir_of` 撞车面扩大 | 否决接受裸 `<change>`；否决改 `named_change` / `feat_dir_of` |
| D6 | 能力登记表（opencode / dsh × sessions / worktrees / app-state），消费方按表判 | 把「降级」从原则变成可执行判据：缺什么、记 N/A 还是红 | 否决 try-catch 猜能力；否决每 skill 自维护能力清单 |
| D7 | DSH 会话删除显式 N/A，引导人工 | 无 CLI 等价，文件删除不可逆且绕过宿主状态账 | 否决直接删 `~/.dsh/sessions` 文件 |
| D8 | 存储版本只认 `session.v4`，未知版本记 `format-unknown` 并降级 | DSH 快速演进，硬解析会静默错读 | 否决猜测结构解析 |
| D9 | 会话目录枚举同时接 `session-<id>/` 与裸 `<id>/` | 子代理会话盘面已实证存在，只认前缀会系统性漏读 | 否决只认 `session-*` |

## 关键取舍

- **数据表 vs 接口**：选数据表 + 读取模块，放弃统一接口；代价是新增宿主要改探测分支，收益是不引入错误抽象。
- **git vs 宿主表**：只读场景以 git 为权威，opencode 表只作补充字段；代价是写治理仍归宿主，需要在能力表里分清读写。
- **归档继承 vs 默认活**：subagent 不在 workspace 登记，只能继承父态；父不可解析记 `unknown`，代价是保留一条不确定记录，收益是不误杀。
- **身份链补步 vs 放宽规则**：选择在 DSH 流程补 `switch` 一步，放弃放宽 `named_change`；代价是多一条流程义务，收益是身份链保持单一方言。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
