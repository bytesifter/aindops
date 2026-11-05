# Tasks：add-prose-style-norm

> 本 change 为规范内容变更 + 一处守卫常量更新（无功能实现任务，测试下限按 AGENTS-openspec.md §二 不适用）。验证锚点：`check_skill_contracts.py`（旧名扫描）、`test_check_norms.py`（既有单测）、`check_norms.py` 全量、`check_skill_copy_sync.py`（镜像一致）、`and-norm-audit` 重跑。与并行 change `add-concept-docs-norm` 的合并顺序：两者对 `norms/agents-defaults.yaml` 编辑在不同顶层段（本 change 动 `prose:`，彼 change 动 `layout.docs`），合入序互不阻塞，两 change 均合入后须复核两段齐全（任务 4.2）。

## 1. 旧名台账登记（norms/retired-names.yaml）

- [ ] 1.1 登记改名条目：`old: AGENTS-language.md` / `new: AGENTS-writing.md` / `since: 实施日`；运行 `python skills/_shared/tests/check_skill_contracts.py` 验证台账可加载、扫描器正常退出。若文件名含大写与点号导致边界匹配不适配，按 design 回退方案登记去 `.md` 串并加注记。验证：脚本退出码 0

## 2. 引用迁移（8 活文件 13 处，行号为 HEAD 4.10 实测）

- [ ] 2.1 `AGENTS.md` 5 处（§一 L13/L17、§二 L28、§五 L84/L91）改为指向 `AGENTS-writing.md`，用途表述同步从「语言政策」扩为「语言 + 文风」。验证：`Select-String -Path AGENTS.md -Pattern "AGENTS-language"` 零命中
- [ ] 2.2 `norms/` 4 文件 5 处（article.md L223、code.md L55/L161、docs.md L70、project.md L200）与 `AGENTS-language.md` 自身 2 处（L1 标题、L285 自引用）改为新名。验证：`Select-String -Path norms\*.md -Pattern "AGENTS-language"` 仅剩 retired-names.yaml 台账行

## 3. 文件改名

- [ ] 3.1 `git mv norms/AGENTS-language.md norms/AGENTS-writing.md`（保留历史）。验证：`git log --follow --oneline -- norms/AGENTS-writing.md` 能追溯旧路径历史；旧路径不存在、新路径存在

## 4. 文风纪律新节与黑名单默认值

- [ ] 4.1 `AGENTS-writing.md` 末尾追加「词汇与语气纪律」节（节号按既有编号顺延）：判据一刀（删词信息不丢 → 删）、法理指针（`./norms/AGENTS-article.md` §3.4 出处闸门三类归属的第四类推论，只指针不复述）、豁免面五项（代码块/日志诊断/RFC2119 对照表/引号提及/语境实义词）、不猎杀修辞一句（对偶排比承重修辞不在射程）、黑名单维护指向 `agents-defaults.yaml` prose 段；同步更新文件头 scope 描述与结尾元数据（最后更新/版本）。验证：新节模态标记全为 [必须]/[禁止]/[推荐]；`Select-String -Path norms\AGENTS-writing.md -Pattern "SHALL|MUST"` 零命中
- [ ] 4.2 `norms/agents-defaults.yaml` 新增 `prose:` 段：初版黑名单（总之、综上、值得注意的是、赋能、不难发现、众所周知等纯填充词；不带语境歧义词）+ 段注释指向 writing.md 新节。验证：`python -c "import yaml;yaml.safe_load(open('norms/agents-defaults.yaml',encoding='utf-8'))"` 通过；`prose:` 与 `layout.docs` 两段并存互不覆盖

## 5. 硬代码依赖与装配面同步

- [ ] 5.1 `skills/_shared/tests/check_norms.py` L63 豁免常量改为 `{"AGENTS-writing.md"}`；运行既有单测 `python skills/_shared/tests/test_check_norms.py` 与全量 `python skills/_shared/tests/check_norms.py`（改名文件的 RFC2119 对照表豁免恢复）。验证：两命令退出码 0
- [ ] 5.2 `.opencode/skills/_shared/tests/check_norms.py` 镜像副本同改 L63；运行 `check_skill_copy_sync.py` 验证镜像一致。[注意] 不碰 `.opencode/.andops-manifest.json` 与 `.opencode/commands/and-localenv-govern.md`（他人未提交改动）。验证：镜像守卫退出码 0

## 6. 全量校验与审计回归

- [ ] 6.1 残留清零验证：按台账扫描范围（AGENTS.md / README.md / norms/ / docs/ / skills/ / cli/README.md，排除 openspec/changes、dev-notes、articles 与 .opencode 镜像）grep `AGENTS-language`，仅剩 retired-names.yaml 台账行；运行 `check_skill_contracts.py` 通过。验证：grep 结果与脚本退出码符合预期
- [ ] 6.2 `openspec validate add-prose-style-norm --type change` 通过；重跑 `and-norm-audit`：重点核对 ①归属与加载（路由表指向 writing.md）、④边界与重复（新节与 article.md §3.4 只指针不复述）、⑦语言政策（模态标记与中英夹杂）。验证：validate 退出码 0，审计报告无新增违规
