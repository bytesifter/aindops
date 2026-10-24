# Tasks

## 1. AGENTS-deploy.md §三 新增 3.1 执行读面

- [x] 1.1 在 §三「就绪读面 JSON 契约」之后新增 `### 3.1 执行读面（长动作可观测）`：长动作定义（build/up/warm，test 豁免及理由）、入口义务（stderr 流式 + 心跳、全静默不超阈值并引用 `./norms/agents-defaults.yaml` 的 `deploy.progress_heartbeat_seconds`、存活由入口自身保证、[禁止] 全量重定向进文件而终端零输出）、消费方三分义务（落盘至目标机一次性域并引用 §五、采样转述摘要、异常取片；[禁止] 前台盲等与全量灌会话）、强度分档（存活硬 / 阶段 `[推荐]`）、非目标（结构化进度格式 / L2 / 永久回放 / 中断信号语义 / 跨用户同分支身份缺口）。验证：条款内模态仅用 `[必须]` / `[禁止]` / `[推荐]`（§六.3），文件内引用均为 `§x.y` 锚格式（§六.4）
- [x] 1.2 核对 3.1 与既有条款无强度冲突：§五（一次性域归属与用后即清）、§七（`--yes` 非交互门禁）、§十（双强度先例）交叉引用一致；文件尾「最后更新」改 2026-10-24、「版本」3.4 → 3.5。验证：通读 §三 / §五 / §七 无同一主题强度不一的重复规则（§六.7）

## 2. agents-defaults.yaml 新增 deploy 默认值段

- [x] 2.1 新增顶层 `deploy:` 段，含 `progress_heartbeat_seconds: 30` 与注释（单位、语义、消费链：AGENTS-deploy.md §3.1 引用），注释风格对齐既有 `machine.observe_section_timeout`。验证：YAML 解析通过（如 `python -c "import yaml,..."`）

## 3. AGENTS-glossary.md 新增术语行

- [x] 3.1 在名词索引表新增「执行读面」行（类型「概念」、一句话辨识中与「观测面（D3）」划清界限、权威指针 `./norms/AGENTS-deploy.md` §3.1）；文件尾版本 0.7 → 0.8、最后更新 2026-10-24。验证：表格列数与既有行一致，指针锚点在 AGENTS-deploy.md 中真实存在

## 4. 体系一致性校验

- [x] 4.1 运行规范一致性检查器 `python skills/_shared/tests/check_norms.py`（绝对路径调用，AGENTS.md §六）。验证：退出 0，无新增违规项
- [x] 4.2 终读三文件联动：AGENTS-deploy.md §3.1 ↔ agents-defaults.yaml `deploy:` 段 ↔ AGENTS-glossary.md「执行读面」行的键名与锚点彼此可达。验证：逐锚点检索命中，三处阈值 / 术语拼写一致

## Workflow follow-up

- 各项目仓 `deploy/deploy.sh` 的自查适配不在本 change 内（入口 = 被部署分支自带的版本，随分支滚动生效）。
- 实现完成并经项目收口要求（含 4.2 检查器与准出流程）后，经 `/opsx-archive` 归档本 change。
