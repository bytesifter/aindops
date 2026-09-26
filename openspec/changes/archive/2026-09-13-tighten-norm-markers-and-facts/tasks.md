## 1. 模态标记三档与严口径

- [x] 1.1 `AGENTS.md` §六.3 由四档收敛为三档（`[必须]/[禁止]/[推荐]`），补「加粗不得用于表达模态，模态一律用方括号标记」并放行 `**[必须] 整句**`；验证：`grep -c '\[参考\]' AGENTS.md` 为 0，且 §六.3 含「加粗不得用于表达模态」
- [x] 1.2 归并三处 `[参考]`：`AGENTS-article:117` 去标记改散文，`AGENTS-docs:66` 改为 `[推荐]`；验证：`rg '\[参考\]' AGENTS.md AGENTS-*.md` 无输出
- [x] 1.3 加粗模态从句改方括号或去粗（`AGENTS-java:5,10`、`AGENTS-go:5,11`、`AGENTS-python:5,134`、`AGENTS-ts:5,114,201`、`AGENTS-ts-vue:5`、`AGENTS-java-spring-cloud:5,24`、`AGENTS-project:91`、`AGENTS-comments:7,161`、`AGENTS-feishu:5,11,14`）；验证：脚本 #11 通过（0.1 依赖 6.1 完成后）

## 2. 事实纪律收敛

- [x] 2.1 `AGENTS-article` §3.4 删除「公认常识豁免」，将 ① 改述为「可核实（来源可指认，不必逐条引注）」；验证：`rg '公认常识|常识豁免' AGENTS-article.md` 无输出
- [x] 2.2 合并 §3.8 的「硬断言必须有出处或标未验证」与「禁止臆断」为一条主规则，并同步 §4.2 检查清单；验证：§3.8 只剩一条未验证规则，§4.2 事实纪律项与 §3.4/§3.8 表述一致

## 3. AGENTS-code 主题边界

- [x] 3.1 删除 `AGENTS-code.md` §一「源文件命名 kebab-case」「目录命名 kebab-case」两条，保留「命名有意义 / 禁止无意义缩写」，加指针「文件 / 目录命名风格见各语言规范」；验证：`rg 'kebab-case' AGENTS-code.md` 无输出，§一 不再声称跨语言统一

## 4. 修复在飞重构回归

- [x] 4.1 `AGENTS-openspec` §四 skill 表恢复为真实 8 项（`new-change/propose/continue-change/apply-change/verify-change/sync-specs/archive-change/explore`）；验证：表列 8 项，且每项在 `.opencode/skills/<name>/` 存在（`openspec-update-change` 消失）
- [x] 4.2 `AGENTS.md` §六.9 示例 `audit-*` 改为 `*-audit`；验证：`rg 'audit-\*' AGENTS.md` 无输出，示例与 `openspec/specs/*-audit` 命名一致
- [x] 4.3 `AGENTS-language` §8.1 / §8.2 的 `❌` 反例还原为无空格形态；验证：两对「✅ 正确」「❌ 错误」行文本不再逐字节相同（长度不同）

## 5. 既有欠账

- [x] 5.1 `SHALL` 改为 `[必须]`（`AGENTS-article:25`、`AGENTS-docs:30,45`）；验证：`rg '\bSHALL\b' AGENTS-*.md` 仅命中 `AGENTS-language` §7.1 翻译对照表
- [x] 5.2 `AGENTS-notebook` §四「不加载的规范」括注改为纯指针（不枚举层成员文件名）；验证：该节不再出现 `AGENTS-comments.md`/`AGENTS-docs.md` 等成员枚举
- [x] 5.3 `AGENTS-project` §5.2 两条近似重复 bullet 合并为一条；验证：该节 bullet 数减少且语义不丢
- [x] 5.4 `AGENTS-ts` 等 shell / heredoc 示例补「Unix shell（bash）」平台注；验证：脚本 #10 提示仍在，但相关示例已含平台标注

## 6. 校验脚本

- [x] 6.1 `check-spec-consistency.sh` #11 升级为「加粗片段含 `必须|禁止|推荐` 且不以 `[标记]` 开头即失败」，去掉「参考」；验证：向临时副本注入 `**禁止使用 X**` 后脚本失败，注入 `**[禁止] X**` 后通过
- [x] 6.2 新增 `SHALL/MUST` 检查并排除 `AGENTS-language` §7.1 对照表；验证：向临时副本注入 `SHALL` 后脚本失败，`AGENTS-language` §7.1 不触发
- [x] 6.3 在 `.githooks/test-check-spec-consistency.sh` 增加 #11 与 SHALL 的测试用例；验证：`bash .githooks/test-check-spec-consistency.sh` 全部 PASS

## 7. 验收

- [x] 7.1 运行 `bash .githooks/check-spec-consistency.sh`；验证：输出 `OK: 规范自一致性校验通过`，无 FAIL
- [x] 7.2 复核工作区回归项已修；验证：skill 表 8 项、§8 反例不同、`*-audit` 示例三项均符合
