## 1. 固定解释器 `engine.py`（先测试后实现）

- [x] 1.1 新建 `skills/validate-article/tests/test_engine.py`，覆盖 7 个原语（`regex_line_scan`、`heading_sequence`、`code_fence_info`、`filename_pattern`、`bytes_fact`、`wordlist_match`、`paragraph_stat`）与 `delete_line` 修复动作的用例，运行测试确认**失败**（尚未实现）
- [x] 1.2 实现 `skills/validate-article/engine.py`：加载 `ruleset.json`、按 `mode` 分流、执行机械原语、输出含 `dimension/rule/severity/issue/line/norm/fixable` 的 findings，运行 `python -m pytest skills/validate-article/tests -q`（或等价）确认**通过**
- [x] 1.3 实现 `bytes_fact`（编码 / BOM / 行尾）与 `--fix`（安全项子集），补充对应测试并确认通过
- [x] 1.4 以现有 `lint.py` 规则集为输入做等价性验证：对同一批文章，`engine.py` 输出与 `lint.py` 的机械项一致（人工比对或脚本 diff），并删除 `skills/validate-article/lint.py`

## 2. 规范定位与抽取（SKILL.md）

- [x] 2.1 改写 `SKILL.md` Step 0：以项目根 `AGENTS.md` 为唯一入口定位规范体系、判定项目类型、确定适用规范集；验证：无任何具体 `AGENTS-*.md` 文件名硬编码
- [x] 2.2 新增 `SKILL.md` Step 1：定义抽取流程与 `ruleset.json` schema（`schema_version`/`source_hash`/`rules[]`/`coverage_gaps[]`），每条规则必引「规范依据」；验证：schema 覆盖 design.md 决策 5 的全部字段
- [x] 2.3 改写 `SKILL.md` L2/L3 步骤为「依据抽取的规则集判定」，删除复述规范正文的规则表；验证：`rg` 在 `SKILL.md` 中不再出现规范正文清单
- [x] 2.4 实现缓存约定：`cache_key = sha256(适用规范内容 + extractor_version + isa_version)`，缓存目录置于 skill 目录之外（`~/.cache/opencode/validate-article/`；Windows 用 `%LOCALAPPDATA%`）；验证：规范未变时二次运行跳过抽取、规范变更时重抽取
- [x] 2.5 实现回落：无法映射原语的规则标 `mode=llm` 并记入 `coverage_gaps`，报告列出；验证：构造一条无法映射的规则，确认降级且缺口可见

## 3. 参考文件与部署收敛

- [x] 3.1 删除 `references/article-types.md`；验证：文件不存在，且 `SKILL.md` 无指向它的引用
- [x] 3.2 瘦身 `references/red-lines.md` 为「红线 → hard-fail 映射机制 + 权威源说明」；验证：文件不再列举红线清单
- [x] 3.3 保留 `references/scoring-rubric.md` 不变；验证：四维权重 / S/A/B/C 仍在该文件
- [x] 3.4 更新 `skills/validate-article/sync.sh` 的缓存目录约定；执行同步并确认引擎与 `SKILL.md` 部署成功

## 4. 规范平面清理

- [x] 4.1 删除 `AGENTS-article.md §一` 中「不改变校验 skill 的自包含性」等规定 skill 实现的表述，使层模型只描述职责与遵循关系；验证：`rg '自包含|运行时从规范文本抽取' AGENTS-article.md` 无输出，且运行 `bash .githooks/check-spec-consistency.sh` 通过

## 5. 集成验证

- [x] 5.1 在无 `AGENTS.md` 的项目中对文章运行校验，确认「规范缺位」提示而非误报；在有规范的项目中确认三层报告完整
- [x] 5.2 运行 `openspec validate refactor-validate-article-norm-driven`，确认 change 通过校验
