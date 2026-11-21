# 迭代技术方案：2026.11.20-skill-input-hardening

- 分支：feature/skill-input-hardening
- 批次：2026.11.20

## 背景与约束

- 本仓零工作负载（`deploy/` 生产镜像清单为空）：部署域是「先测试、后构建」的执行载体，无应用运行时对象。
- 契约面不可动：`_shared/references/inventory-contract.md`、`report-contract.md`、`safety-redlines.md` 是各主题唯一权威；norms 正文只加指针行，不复述表格正文（`AGENTS.md` §六.10）。
- 平台事实：宿主 `skill` 工具零参数（入参只能靠 `SKILL.md` 表可见）；DSH 宿主无会话映射（`entry_fingerprint.session` 记 `N/A（宿主不支持会话映射）`）。
- 门禁引擎只读：`worktree_merge_check.py` / `worktree_ops_gate.py` 由准出与准入共用，本条迭代不改其判定语义。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 盘点过滤在「收集后、输出前」投影；`--output-dir` 显式触发分片 | 查询层下推会打穿回退链与逐级记因（「未观测 ≠ 空集」纪律），且会话关联需全量才能算 category | 下推（否）；默认即分片（否，破扫描型 L0 兼容） |
| D2 | 入参表六列（参数/必填/默认/类型/引擎绑定/缺席行为）+ I6 三层断言 | 「参数被消费」的机械可证形态只有「出现在脚本解析面」；六列是可判定最小集 | 自由表+LLM 判定（否，不可复核）；YAML frontmatter（否，触发 I7 许可集超集） |
| D3 | `check` 在 verb 层做全参数扫描兜底（镜像 `verb_recycle`），未知参数 fail-fast | 主解析器遇 `--env` 即 break 是公共缝，动它越界；verb 私有参数归 verb 层 | 改主解析器（否）；就地判定扫 `"$@"`（否，留第二判定源） |
| D4 | `job_submit` 在 apply 前只读探测同名 Job（absent / active / terminal / unknown 四态，unknown fail-closed） | `kubectl apply` 对同名未变对象返回成功（unchanged），不报 AlreadyExists；不探测即静默复用死 Job | 依赖 apiserver 报错（否，语义错误）；终态自动删（否，越过安全地板「自愈可逆」门槛） |
| D5 | 入口权威表 28 行 + 三分法；host 域按 B 档（可指认 + 指纹）落地 | 固定 master 会判正确场景违规（`and-env-diagnose` 可分发、`and-localenv-*` 对象是本机）；「是否在正确入口跑过」由指纹复核 | 固定 master + 例外表（否，例外表即第二权威，待人裁决再切） |
| D6 | 声明面候选清单收敛到 `agents-defaults.yaml` 的 `hosts` 段；py/sh 读段、TS 由 `HOST_PROFILES` 派生并由守卫反向校验 | 清单散在 6 处是分裂的物理成因；TS 运行时读 YAML 脆弱，故取「单一 TS 源 + 反向断言」 | 只加断言不收敛（否，仍要人肉改多处）；清单进 openspec context（否，非跨项目默认值） |

## 关键取舍

- **证据强度 vs 执行成本**：本轮改动集中在 skill 契约 / 引擎脚本 / 声明清单，单元层（pytest 580）与 systest 层（entry-contract 213 断言）已覆盖全部可判定面；e2e 对零工作负载无新增判定对象，故在测试计划中显式 `not_needed` 并给理由（非静默跳过）。
- **host 域 A/B**：B 档换掉了「固定 master」的强判定，代价是 host 域合规依赖报告指纹复核而非机械阻断；A 档的代价是造例外表并引入第二权威。
- **去重粒度**：28 份入口章只删除 3 处纯裸复述句，其余重复句夹带 skill 私有细节（单写者 / 本轮输入门槛），删之会丢约束——选择保留细节 + 指针。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|---------|---------|---------------|-----------------|
| 无 | 契约 / 无 | 否 | 无 |
