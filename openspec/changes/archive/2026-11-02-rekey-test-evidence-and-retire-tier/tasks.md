# Tasks

> 载体：纯标准库 Python（门禁引擎与测试）+ Markdown 规范文本；入口侧为 bash（仅注释）。
> 基线：本 change 开工前 `skills/_shared/tests` 39 例全绿、守卫 0 违规。
> 顺序依赖：1（证据寻址）与 2（删档位）改同一段判定，须先 1 后 2（2 的新用例依赖 1 的解析函数）；
> 3（规范）须在 1–2 语义定稿后写；5（计划产物）最后，用于自称态。

## 1. 证据寻址改为指纹事实

- [x] 1.1 编写测试：新增 `resolve` 语义用例——跨目录指纹命中 / 无命中 / 只扫 `latest/` 不扫 `runs/` / 同指纹多命中按路径排序取第一 / 逐单位分处不同 feature 目录仍各自命中 / e2e 单文件形态。验证：新增用例先全红（实现未就绪），且每条断言写明期望的 `evidence_source`。
- [x] 1.2 实现 `resolve_evidence(dirpath, layer, unit, fp)`：glob `dev-notes/test-reports/*/latest/<layer>[/<unit>]/summary.json`，按 `code_fingerprint == fp` 过滤，命中集合按完整路径字符串排序取第一。验证：1.1 全绿。
- [x] 1.3 在 `layer_status` 中以 `resolve_evidence` 替换固定 `evidence_root` 读取；`judge` 不再拼接 `dev-notes/test-reports/<feature>/latest`。验证：模块内 `grep -n 'test-reports'` 只剩 docstring 与 `resolve_evidence` 一处；1.1 全绿。
- [x] 1.4 输出新增 `evidence_source`（键为 `<layer>/<unit>`，e2e 为 `e2e`；值为采信证据所在的 feature 目录名），并补断言「值等于实际放置目录」。验证：判定 JSON 含该键，且与测试夹具目录名一致。
- [x] 1.5 无命中时的 `reasons` 文案改为可定位：含当前指纹前 7 位与已扫描的 feature 目录数。验证：断言理由文本同时含指纹前缀与扫描数。
- [x] 1.6 改写受影响的存量用例：原 `test_stale_fingerprint_blocks` 语义改为「证据存在但指纹不匹配 → 该层 missing（不采信）」；原以固定目录为前提的夹具改为经 `resolve` 命中。验证：改写后用例仍覆盖「不采信」这一实质，`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿。

## 2. 删除门禁档位（tier）

- [x] 2.1 编写测试：无计划 → 阻断（含「无表态视同三层全需要」）；计划三层全 `not_needed` 且理由非空 → 放行；某层 `needed` 缺匹配指纹证据 → 阻断；`not_needed` 空理由 → 视同 `needed`；判定 JSON 不含 `tier` 键。验证：新增用例先全红。
- [x] 2.2 删 `has_code_tasks()`；删 `judge` 的两条 `tier` 返回分支（`tier: 1` / `tier: 2`）；`judge` 签名去掉 `has_code_tasks`；`main()` 不再计算它。验证：2.1 全绿，且 `grep -n 'has_code_tasks\|"tier"' skills/_shared/worktree_merge_check.py` 无输出。
- [x] 2.3 更新模块 docstring 与 `--help` 文本：输出契约改为 `{allowed, reasons, per_layer, task_completeness, evidence_source, plan_source}`；`--change` 说明收窄为「定位计划与 change 目录」。验证：`python skills/_shared/worktree_merge_check.py --help` 文本与实现一致。
- [x] 2.4 全量回归：`python -m pytest skills/_shared/tests -q`。验证：全部用例通过、零失败、零错误、无空理由跳过。
- [x] 2.5 守卫回归：`python skills/_shared/tests/check_skill_contracts.py`、`python skills/_shared/tests/check_norms.py . --format text`、`python skills/_shared/tests/check_verification_pipeline.py`。验证：三条均 exit=0。
- [x] 2.6 实测判定耗时：对当前 worktree 跑 `python skills/_shared/worktree_merge_check.py --dir <worktree> --change rekey-test-evidence-and-retire-tier`。验证：单次耗时 < 1 秒（记录实测值入证据报告；超阈值则按 design.md D5 风险条加索引缓存后再测）。

## 3. 规范口径对齐

- [x] 3.1 `norms/AGENTS-test.md` §3.1 / §3.2：`<feature>` 口径写死（计划 = change 名；证据目录 = 执行单元标签，判定按 `code_fingerprint`）；补「无计划即阻断（未表态 = 未豁免）」与「文档型 change 的表态写法（三层 `not_needed` + 理由）」；版本 2.5 → 2.6、最后更新改为 2026-11-01。验证：`check_norms.py` exit=0，且该两节分别含「change 名」「code_fingerprint」「not_needed」。
- [x] 3.2 `norms/AGENTS-openspec.md` §二：加一句「三类任务关键词归类不得充当『是否需要测试』的判据（唯一权威是测试计划的表态段）」；版本 2.15 → 2.16、最后更新改为 2026-11-01。验证：该句存在且 `check_norms.py` exit=0。
- [x] 3.3 `skills/and-feature-admit/references/integration-standards.md` §三：删「档位分治」两档描述，改为单一通道（计划表态 + G3）；`skills/and-feature-admit/SKILL.md` 门禁行与报告骨架中的「门禁档位」改为「计划表态」；同步 `.opencode/skills/` 副本。验证：两文件中不再出现「档位 1 / 档位 2」。
- [x] 3.4 `skills/and-feature-qualify/references/verify-standards.md` 与 `skills/_shared/references/verification-pipeline.md` 中涉门禁档位的表述同步。验证：`Select-String '档位'` 在上述 skill 文件中只命中 `profile` 义（逐条核对并在 report 记下条数）。
- [x] 3.5 术语回归：`norms/AGENTS-glossary.md` 若收「档位」则改为仅 `profile` 义。验证：glossary 无门禁档位条目或已限定为 profile（`check_norms.py` exit=0）。

## 4. 入口注释与镜像同步

- [x] 4.1 `deploy/deploy.sh` 的 `feat_dir()` 注释删去「=change 名 / 与合并门禁一致」的断言，改为「纯组织标签，不参与判定」。验证：`bash -n deploy/deploy.sh` exit=0，注释文本不含「与合并门禁一致」。
- [x] 4.2 再生 `.opencode/skills/` 副本：`python skills/_shared/local_copy_sync.py`。验证：`python skills/_shared/tests/check_skill_copy_sync.py` exit=0，且 `skills/` 与 `.opencode/skills/` 同名文件 SHA256 全等。

## 5. 本 change 的计划产物

- [x] 5.1 产出 `dev-notes/test-plans/rekey-test-evidence-and-retire-tier/README.md`：决策摘要 + ` ```test-stances ` 段（unit / systest / e2e 全 `needed`）+ 分层映射与通过标准 + 覆盖取舍 + 最后更新 / 版本。验证：`extract_declared_stances` 解析为三层 `needed`（判定输出 reasons 中不再出现「测试计划缺失」），且 `test_units` 的 4 份义务与映射表一致。

## Workflow follow-up

- 准出：按新语义判定自身——证据经 `code_fingerprint` 命中，`evidence_source` 非空，`allowed=true`。
- 合并入 `master` 后，在途 change（`add-host-govern-skill` / `add-host-clean-file-sweep` / `tune-host-govern-thresholds` / `add-owner-gate-for-environment-destructive-ops`）各自补测试计划后重走准入。
- 归档本 change（`.openspec.yaml` 已声明 `skip_specs: true`）。
