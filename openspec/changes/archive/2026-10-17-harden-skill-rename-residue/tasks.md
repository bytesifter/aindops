# Tasks

> 交付物：L1 清场（幽灵 skill + 幽灵 spec）+ L2 CLI 存在谓词 + L3 仓库级探针 + L4 改名纪律。执行顺序按依赖：清场 → CLI → 门禁 → 规范 → 集成验证。
> 关键回归判据：R3（`git grep` 旧名 = 0）与下游 `and-env-ready` S0。

## 1. 清场（L1：幽灵 skill + 幽灵 spec）

- [x] 1.1 退役前逐条比对：确认两个幽灵 spec 的每条 requirement 已被 skill `references/` 承载（`and-readiness` 的「机器底座只读转述面」→ `skills/and-env-ready/references/readiness-standards.md`；`and-qualify` 的三条一致性核对要求 → `skills/and-feature-qualify/references/verify-standards.md`），产出比对结论落 `dev-notes/test-reports/harden-skill-rename-residue/retire-check.md`；验证：该文件存在且逐条给出「旧 spec 要求 → 新载体文件+位置 → 结论」，无"未承载"项
- [x] 1.2 删除 skill 空壳目录 `skills/and-validate-article/` 与 `.opencode/skills/and-validate-article/`（含被忽略的 `__pycache__`）；验证：`skills/` 与 `.opencode/skills/` 下「`and-*` 目录且缺 `SKILL.md`」的扫描均无输出
- [x] 1.3 删除幽灵 spec 目录 `openspec/specs/and-qualify/` 与 `openspec/specs/and-readiness/`；验证：`openspec list --specs --json` 不含二者，且 `openspec validate --all`（或等价全量校验）仍通过

## 2. CLI 存在谓词硬化（L2）

- [x] 2.1 在 `cli/src/opencode.ts` 的 `listSourceSkills` 增加「含 `SKILL.md`」判据（保持 `and-` 前缀与 `_shared` 独立分支不变）；验证：`cd cli && npm run build` 成功（tsc 无错）
- [x] 2.2 重建并同步提交产物 `cli/dist/`；验证：`cli/dist/opencode.js` 含新判据（grep 命中），且 `git status` 显示 `cli/src` 与 `cli/dist` 同批变更、无单独漂移
- [x] 2.3 行为验证（临时目标目录，不污染仓库）：在源 `skills/` 下临时建 `and-foo/`（无 `SKILL.md`）→ 对临时目标跑 `and update --yes`，对比快照——不生成 `and-foo.md`、不拷贝 `.opencode/skills/and-foo/`、清单不含 `and-foo`；再删掉源侧 `and-foo/` 并对已生成的临时目标跑 `and update --yes`，验证悬空项被反向清理（含回收空目录）；验证：两次前后目录树与清单快照符合预期
- [x] 2.4 覆盖 `specs/andops-cli/spec.md` 四条 scenario（重点两条新增：「and- 目录缺 SKILL.md 不视为 skill」「缺 SKILL.md 的 and- 目录由 update 反向清理」）。CLI 无测试框架，故以 2.3 的观测量为证据；验证：测试报告列出四条 scenario 各自的观测证据（命令 + 结果）

## 3. 仓库级门禁探针（L3）

- [x] 3.1 新增 `skills/_shared/tests/check_skill_residue.py`（含 `main()`，不变量通过返回 0、否则非零）：I1 报「`skills/` 与 `.opencode/skills/` 下 `and-*` 目录缺 `SKILL.md`」；I2 报「`openspec/specs/` 下 `and-*` 能力目录无对应 `skills/<id>/SKILL.md`」；验证：脚本对当前仓（注入一个临时空壳 fixture）能报出、清场后对真实仓无输出
- [x] 3.2 新增 `skills/_shared/tests/test_check_skill_residue.py`（pytest，用临时目录构造正反例 fixture：空壳 skill、悬空 spec、合法 skill + 合法 spec）；验证：`python -m pytest skills/_shared/tests/test_check_skill_residue.py` 通过
- [x] 3.3 同步副本 `.opencode/skills/_shared/tests/`；验证：`python skills/_shared/tests/check_skill_copy_sync.py` 报「0 处不一致」

## 4. 规范（L4：改名纪律）

- [x] 4.1 在 `norms/AGENTS-skill.md` 补「改名 / 移动 skill 纪律」：① 旧名终检须在 merge（及携带 change 归档）**之后**复跑；② 引用被改名对象的**在飞 change** 须在合并前同步改名，或收敛其 spec delta 目标；并同步该文件的「最后更新 / 版本」；验证：`python skills/_shared/tests/check_norms.py` 通过（含元数据与 §锚检查），且正文含上述两条

## 5. 集成验证

- [x] 5.1 源仓重生成：在 andops 源仓跑 `and update --yes`；验证：`.opencode/.andops-manifest.json` 与 `.opencode/commands/` **不含**旧名 `and-validate-article`，且 `python skills/_shared/tests/check_skill_copy_sync.py` 报 0 处不一致
- [x] 5.2 复跑 R3 终检：`git grep -nE "and-(qualify|admit|discard|tidy|readiness|release|machine|validate-article)([^-a-z]|$)" -- . ":(exclude)openspec/changes/**" ":(exclude)dev-notes/**" ":(exclude)articles/**"`；验证：**0 命中**（当前基线为 8 命中，全在已清理的两个幽灵 spec）
- [x] 5.3 下游自愈：在 `mynewapi` 跑 `and update`；验证：幽灵 command 文件与副本目录被 prune、`.andops-manifest.json` 不再含旧名，`bash .opencode/skills/and-env-ready/scripts/checks/check.sh --repo /d/code/mynewapi` 的 **S0 = PASS**
- [x] 5.4 在飞 change 引用处置：按 4.1 条款处置 `openspec/changes/align-machine-image-reclaim-guard/design.md` 中 `and-readiness` 旧名引用（同步改名，或确认其无 spec delta 依赖并记录）；验证：该在飞 change 内 `git grep` 旧名 = 0（或记录为"无 delta 依赖、暂留"并有理由）
- [x] 5.5 产出测试报告落 `dev-notes/test-reports/harden-skill-rename-residue/`；验证：报告存在且含 5.1–5.4 的可复现证据与结论（含 R3 复跑、`and-env-ready` S0 转绿）
