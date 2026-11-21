# Tasks：会话删除通道升级

## 1. 契约先行

- [x] 1.1 `skills/_shared/references/lifecycle-object-contract.md:86` 的 `delete-session` 行：`phase` 改 `discard / tidy`、`executor` 增 `and-env-tidy`；`:99` 的 DAG 注释同步；未归档即删的跳过语义保持 `blocked（先归档）`；验证 `python skills/_shared/tests/check_contracts.py` rc=0
- [x] 1.2 同文件变更履历追加一条（日期 + 一句话）；验证 履历与正文一致
- [x] 1.3 `skills/_shared/references/reclaim-contract.md:13` 会话段改口径（tidy 可经通道删除，授权形态指消费 skill），`:57` 的「会话不走本表」补删除态；验证 无判据正文重复（判据仍在 `safety-redlines.md` §二）

## 2. 安全地板与能力表

- [x] 2.1 `skills/_shared/references/safety-redlines.md:31` 补「tidy 亦经此唯一通道、授权形态见消费 skill」，判据正文不外移；验证 `check_contracts.py` rc=0
- [x] 2.2 `skills/_shared/references/inventory-contract.md:188` dsh 行与 `:207` 履历补「删除通道已具备、可被 tidy 消费」；验证 能力表与实现一致

## 3. tidy 侧标准

- [x] 3.1 `skills/and-env-tidy/SKILL.md:63` 会话义务改写：归档 + 可删（前置 = 已归档 + 代码工作已入 git + `dry_run` + 批清单一次授权）；保留 `[禁止]` 直接删宿主文件的红线；验证 `python skills/_shared/tests/check_skill_contracts.py` rc=0
- [x] 3.2 `skills/and-env-tidy/references/governance-standards.md:54` 已归档会话审计节：候选 → 授权 → 执行三段补齐，`blocked-host` 复查口径落地；验证 标准与 SKILL 不重复、指针一致

## 4. discard 侧标准与镜像副本

- [x] 4.1 `skills/and-feature-discard/references/discard-standards.md:34` 会话候选授权形态改批量（含降档规则），`:74` 执行序列不变，`:100` 表格补 `path` 与降档列；验证 `check_skill_contracts.py` rc=0
- [x] 4.2 同步 `skills/and-feature-inspect/references/inspection-standards.md` 与 `skills/and-env-inspect/references/inspection-standards.md` 的同文副本；验证 三处文本一致（diff 无差异）
- [x] 4.3 同步 `.dsh/skills` 副本；验证 `python skills/_shared/tests/check_skill_copy_sync.py` rc=0

## 5. 验证与产物

- [x] 5.1 报告字段核对口径落标准：`discard-standards.md` §三 与 `governance-standards.md` §四 写入「会话删除结果逐条 [必须] 含 id / 代码工作已入 git 判定 / 授权标记 / `dry_run` 预览结果 / 四态；`blocked-host` 记原因并标注『已复查 N 轮』」；实跑核对由准出后 master 侧治理轮执行并并入关闭依据（本树不跑 tidy）；验证 `check_skill_contracts.py` rc=0 且两处文本一致
- [x] 5.2 `blocked-host` 复查口径落标准：SKILL 与治理标准写明「记因 + 下一轮自动复查一次 + 标注复查轮次」；实跑复验归 master 侧治理轮（验收判据 = 报告出现 `blocked-host(<原因>, <id>)` 与「已复查 1 轮」）；验证 两处文本一致、`check_skill_contracts.py` rc=0
- [x] 5.3 跑全量守卫；验证 `pytest skills/_shared/tests -q` 全绿、`check_norms.py .` / `check_contracts.py` / `check_skill_contracts.py` 全 rc=0
- [x] 5.4 迭代三件套「下游承接项」写明 BREAKING（tidy 可删会话）；验证 与 `requirements.md` / `design.md` 一致

## Workflow follow-up

- 准出报告写「实施发现 + 待登记清单」，交 admit 归口；`blocked-host` 实跑复验证据随 master 侧治理轮并入。
