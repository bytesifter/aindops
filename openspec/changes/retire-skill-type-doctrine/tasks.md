# Tasks

## 1. 文档三处

- [ ] 1.1 `docs/technical/mode-system.md` §2 标题改为「skill 与 mode（包与格子）」，正文不动
- [ ] 1.2 `docs/reference/mode-matrix.md` §3 读法删除「一个 skill 可包多个 mode；类型与环属于 mode，不属于 skill。」整条
- [ ] 1.3 `docs/architecture/system-model.md` 结构说明删尾句，保留「`skill`：mode 的包；一个 skill 可有多个 mode。」

## 2. 规范禁则

- [ ] 2.1 `norms/AGENTS-skill.md` §二 禁则改写为「[禁止] 给 skill 赋**单一**类型标签（流程类 / 能力类 / 入口层）」
- [ ] 2.2 复核 `norms/AGENTS-glossary.md` / 其他 `norms/*.md` 无同源表述残留

## 3. SKILL 抬头与模板

- [ ] 3.1 17 份 `skills/*/SKILL.md` 抬头改为「**模式**（\`profile\` / \`action\` 选择）：」
- [ ] 3.2 `skills/_shared/references/mode-schema.md` §三 模板同改
- [ ] 3.3 `skills/_shared/tests/test_check_skill_contracts.py` 两处夹具（`:31`、`:111`）同改

## 4. 镜像与守卫

- [ ] 4.1 运行 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills` 镜像
- [ ] 4.2 跑 `check_skill_contracts.py` / `check_docs.py` / `check_skill_copy_sync.py` / `check_norms.py <仓库根>`，全绿
- [ ] 4.3 全仓 `git grep -n "不属于 skill"` 与 `"类型属于 mode"` 零命中（`openspec/changes/**`、`dev-notes/**`、`articles/**` 除外）

## 5. 迭代材料（准出前置，另开时执行）

- [ ] 5.1 迭代目录 `dev-notes/feature/2026.11.18-retire-skill-type-doctrine/` 的 `requirements.md` / `design.md` / `test-plan.md`（本 change 只授权改措辞，三件套按 `AGENTS-docs.md` §1.8 起草）
- [ ] 5.2 迭代 README 页脚：批次 / change 清单 / 内容面 `norm`
- [ ] 5.3 D-06 拒绝理由的更正交 master 侧台账单写者（不在本 change 落笔）
