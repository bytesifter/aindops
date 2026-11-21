# 内容面审计：norm 面（增量面，2026.11.20-skill-input-hardening）

- 时间：2026-11-21 10:15:00
- 路由依据：迭代页脚 `**内容面**：mixed` → `closeout-orchestration.md` §三；article / code 面无对象，design 面本轮未改 `docs/` 设计文档体系（判无对象）
- **范围声明**：本文件是**增量面审计**——审计对象 = 本轮改动触及的规范 / 契约文件，不是全仓八维度全量审计；全量审计归 `and-norm-audit`（另立轮次）

## 机械检查器（8 件，rc 全 0）

| 检查器 | 结果 |
|--------|------|
| `check_norms.py .` | errors 0 / warnings 0 / rc=0 |
| `check_skill_contracts.py` | 0 处命中（含新增「引擎绑定」「入口锚点」两维度） |
| `check_declaration_uniqueness.py` | 0 处命中（清单权威 0 / 写点 0） |
| `check_docs.py` | `[docs] OK` |
| `check_skill_copy_sync.py` | 0 处不一致（1 个宿主镜像） |
| `check_base_definition.py` | 0 处违规 |
| `check_contracts.py` | `[contracts] OK` |
| `openspec validate` ×6 | 6/6 valid |

## 语义增量复核（本轮改动文件）

| 文件 | 改动性质 | 判定 | 依据 |
|------|----------|------|------|
| `norms/AGENTS-skill.md` §三 | 新增 1 行指针（入参表 → `skills/_shared/references/skill-input-contract.md`） | 合规 | 不复制表格正文（`AGENTS.md` §六.10）；指针式入参表形态 |
| `norms/agents-defaults.yaml` | 新增 `hosts` 段（`dirs` / `marker`） | 合规 | 可迭代默认值集中（`AGENTS.md` §六.5）；正文语义留在 `base-definition.md` §六 |
| `skills/_shared/references/base-definition.md` §六 | 候选集字面改指针 | 合规 | 语义三态未变；`[禁止] 自动删除` 原句保留 |
| `skills/_shared/references/safety-redlines.md` §一 | 4 行清单 → 28 行权威表 + 三分法 | 合规 | 主题单一权威（`AGENTS.md` §六.7）；表由守卫按目录推导成员集 |
| `skills/_shared/references/skill-input-contract.md`（新增） | 入参表形态唯一权威 | 合规 | 随包标准（`AGENTS-skill.md` §四）；规则面一行留在 norms（§六.8 Q1 作者集判定） |
| `skills/_shared/references/report-contract.md` §三 | Envelope 增 `entry_fingerprint` | 合规 | 四字段 + `N/A（<原因>）` 降级记法（`base-definition.md` §七） |
| `skills/_shared/references/inventory-contract.md` | 新增「范围过滤与分片输出」节（0.2 → 0.3） | 合规 | 13 类闭集与锚点映射表；版本记录补行 |
| `skills/and-env-diagnose/references/readiness-standards.md` | 新增声明面唯一性行（处置三要素） | 合规 | 只读诊断不自动删除；判据指针到原语输出 |
| 28 份 `SKILL.md` 入参表 + 入口章 | 六列表 + 权威表指针 + Step 0 / 指纹义务 | 合规 | 各 skill `version` 均提升；副本经 `local_copy_sync` 同步且 `check_skill_copy_sync` 0 不一致 |

## Findings

- **CRITICAL：0**
- **WARNING：0**
- **SUGGESTION：1** —— `skills/and-localenv-clean` / `and-localenv-migrate` 的 `不适用（无引擎消费面）` 覆盖其 19 / 6 个声明型参数：这些参数由模型按标准驱动解释、无脚本参数消费，标法符合契约 §三；若后续接入引擎，须同轮改绑定列（记账，不阻断）。

## 备注

- 本轮修改过 UTF-8 BOM 风险点（PowerShell 写回曾引入 BOM）：全部改动文件已逐一扫描，无 BOM 残留；F-97（受管文件 BOM 守卫）的必要性由本次实测加强，台账侧由 master 单写者登记。
