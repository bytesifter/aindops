# Tasks

## 1. 契约边界与 master 收口（skill 侧：策略 / 契约）

- [x] 1.1 从 `skills/_shared/references/classify-contract.md` 删除 master 脏的**动作正文**（`add -A` 收口提交叙述），改为只声明输出 `{is_master, dirty, owner:"and-admit"}`；验证：`grep -n "add -A" skills/_shared/references/classify-contract.md` 无命中
- [x] 1.2 调整 `skills/_shared/worktree_classify.py`：master 脏只置 `dirty` 与归属字段，移除任何"执行动作"语义；验证：`python skills/_shared/tests/test_worktree_classify.py` 通过，且输出对象无动作字段
- [x] 1.3 在 `skills/and-admit/references/integration-standards.md` 明确「master 收口动作唯一权威」：收口仅限本次运行产物、超范围停下、不以 in-progress 门控；验证：与 `specs/and-admit/spec.md` 的 MODIFIED 要求逐条一致（人工比对）
- [x] 1.4 `skills/and-admit/SKILL.md` 收口义务改为指针引用 integration-standards，不复述；验证：`grep -n "add -A" skills/and-admit/SKILL.md` 无命中
- [x] 1.5 复述改指针：`gate-contract.md` 的会话活跃公式、`governance-standards.md` 的处置类型、`verify-standards.md`/`integration-standards.md` 的 seed/未就绪三态、各 `SKILL.md` 的执行入口复述，统一改为指针引用唯一权威；验证：逐文件 `grep` 确认无重复正文，`openspec validate --strict` 通过

## 2. 默认值收敛（方案 A）

- [x] 2.1 `skills/_shared/worktree_classify.py` 去掉 `--idle-days` 的 `default=2`，改为必传；验证：不传参运行退出非 0 且提示需提供
- [x] 2.2 在 `skills/and-tidy/SKILL.md` 明确解析链「本次输入 > `.opencode/andops.yaml` 的 `skills.and-tidy.idle_days` > failsafe」，并传参给 `_shared`；验证：临时改项目声明面键值后重跑，分类结果随值变化
- [x] 2.3 把引用「默认见 `.opencode/andops.yaml` 的 `skills.and-tidy.idle_days`」的契约（classify/gate/governance/verify）改为指向该单一声明；验证：`grep -rn "idle_days\|idle-days" skills` 中默认值仅在项目声明面声明（契约只引用）
- [x] 2.4 为本仓库补齐 `.opencode/andops.yaml` 的 `skills.and-tidy.idle_days` 键（消除空头键）；并把 `>` 说明行改为 `#`（原文件为**非法 YAML**，任何解析器读不了）；验证：`yaml.safe_load` 可解析且含该键

## 3. CLI 声明面投递（init / update / manifest）

> CLI 无测试框架、无 YAML 依赖：键校验用**行式解析**（不引新依赖）；验证以「构建后的 CLI（`node cli/dist/index.js`）在临时目标目录演练」为准。

- [x] 3.1 新增 `cli/templates/andops.yaml.template`（含 `active` 占位与 `skills.and-tidy.idle_days: 2`）；验证：`python -c "import yaml;yaml.safe_load(open(...))"` 可解析且含 `skills.and-tidy.idle_days`
- [x] 3.2 `and init` scaffold `.opencode/andops.yaml`：不存在则生成、存在不覆盖、模板缺失跳过并报告；验证：临时目标跑 `node cli/dist/index.js init --repo <andops> --yes` → 文件存在；已存在再跑内容不变
- [x] 3.3 `and update` backfill 缺失声明面 + **键校验（行式解析，不引依赖）**（只补缺失键、不覆盖已存在值）；验证：临时旧项目（无 andops.yaml）跑 update 生成占位；改过值跑 update 值不变；缺 `skills.and-tidy.idle_days` 键 → 补齐并报「空头键」
- [x] 3.4 `and init/update` 写 `.opencode/.andops-manifest.json`（`{cliVersion, schema, faces}`），缺失视为旧版重建；验证：跑 update 后文件存在且字段齐全；删后重跑重建
- [x] 3.5 update 安全边界：prune 仍**仅 `and-*`**；声明面 / 清单由 3.2–3.4 处理、**不入 prune**；验证：含 `my-tool/` 与 `openspec-*` 的目标跑 update 后这些文件未变
- [x] 3.6 构建 CLI 使改动生效：`npm --prefix cli run build`（tsc → `cli/dist/`）；验证：`node cli/dist/index.js --version` 输出 `0.1.0`，且 3.2–3.5 的演练用**构建产物**执行

## 4. 契约一致性校验（确定性）

- [x] 4.1 新增校验脚本：共享契约中不得出现执行动作动词（`add -A` / `branch -d` / `merge --no-ff` / `kubectl`）；验证：对当前 `skills/_shared/references/*.md` 运行应报告 0 命中，故意插入一条应被捕获
- [x] 4.2 新增校验脚本：默认常量不得散落 skill 策略 / 共享契约 / 编排（阈值等只能由项目声明面声明 + 机制层兜底）；验证：运行报告 0 散落，临时在 SKILL 写入常量应被捕获
- [x] 4.3 新增校验脚本：声明面键存在性（契约引用的键在 `.opencode/andops.yaml` 存在）；验证：删键后运行报告「空头键」，补回后通过
- [x] 4.4 新增校验脚本：`.opencode/skills/` 副本与 `skills/` 源一致；验证：`and update` 后运行通过，手动改副本后运行报不一致

## 5. 集成验证

- [x] 5.1 运行第 4 组全部校验脚本，全绿；验证：脚本退出码 0
- [x] 5.2 存量迁移端到端演练：构造一个旧版目标项目（无 andops.yaml / 无 manifest），执行 `and update`，确认 backfill + 清单 + 副本刷新 + 用户文件不变；验证：演练脚本断言全部通过
- [x] 5.3 在 master 集成层跑 `openspec validate --strict`（含本变更 spec delta）与既有单测，全绿；验证：命令退出码 0，无失败
