# align-skill-norm-pointer 任务 6.1 证据（收口套件全量跑）

- 日期：2026-11-05
- 命令：`python -m pytest skills/_shared/tests -q` → **176 passed**（含 check_norms 三检查自测、norms_resolver 测试、验证流水线一致性检查、skill 契约守卫）
- `python skills/_shared/tests/check_verification_pipeline.py` → **0 处违规**
- `python openspec/changes/align-skill-norm-pointer/_inspect.py`（check_norms 全量封装）→ **errors: 0, warnings: 0**
- 本轮修复：`integration-standards.md` §九拆行消解行级锚归属误报（自指锚「本文 §八」「本文件 §六」与 norms 引用分行）；3 个 SKILL.md（and-env-ready / and-feature-discard / and-machine-manage）任务组 3 补 norms 指针后按 pipeline 契约⑤补「引用基准」声明并升 version（0.8.1 / 0.2.1 / 0.7.1）

## 改动文件 SHA256 指纹

| 文件 | SHA256（前 16 位） |
|------|--------------------|
| `AGENTS.md` | `2beefd957d52fd66` |
| `norms/AGENTS-skill.md` | `9a5347e4bdc54145` |
| `skills/_shared/references/classify-contract.md` | `f3e8dd1e35a5657f` |
| `skills/_shared/references/gate-contract.md` | `9e426789269986c6` |
| `skills/_shared/references/inventory-contract.md` | `aea19c2ef6577871` |
| `skills/_shared/references/verification-pipeline.md` | `789046e1150c2ec2` |
| `skills/_shared/tests/check_norms.py` | `20b64e376c3dc25b` |
| `skills/and-article-validate/references/red-lines.md` | `dca3ca17094bae12` |
| `skills/and-design-audit/references/audit-standards.md` | `397a0b877b992323` |
| `skills/and-env-ready/SKILL.md` | `c5083844a12adb6b` |
| `skills/and-env-ready/references/readiness-standards.md` | `8a7d6d451b5f6552` |
| `skills/and-env-tidy/SKILL.md` | `aef09ad12b8e2c4d` |
| `skills/and-feature-admit/SKILL.md` | `078a8252f6b351d2` |
| `skills/and-feature-admit/references/integration-standards.md` | `2da907dadc854a3d` |
| `skills/and-feature-discard/SKILL.md` | `ce17c04cac68ba9b` |
| `skills/and-feature-discard/references/discard-standards.md` | `529ca0dcaceb0448` |
| `skills/and-feature-qualify/SKILL.md` | `9ab1b300377f6f86` |
| `skills/and-feature-qualify/references/verify-standards.md` | `f4fe642f37568c3b` |
| `skills/and-implementation-audit/references/audit-standards.md` | `4a97a798be953324` |
| `skills/and-localenv-govern/references/migration-standards.md` | `a4687fff6b611481` |
| `skills/and-machine-manage/SKILL.md` | `27e9a8ef596fc485` |
| `skills/and-machine-manage/references/machine-standards.md` | `14662c54953295c7` |
| `skills/and-norm-audit/SKILL.md` | `7ae24915044988d7` |
| `skills/and-norm-audit/references/audit-standards.md` | `4fb16d79a87a0716` |
| `skills/and-upstream-audit/references/audit-standards.md` | `d12d18f6f726cf30` |
