# Tasks

## 1. AGENTS-test.md 完备性条款（四节）

- [x] 1.1 §3.2 新增**计数口径**条款：计数单元 = 被测框架的原子用例；无法产出原子计数的套件级执行按套件计 1 例，且 [必须] 在 `report.md` 标注口径。验证：通读 §3.2，五桶 / 零用例 / 用例数变化既有条款无语义冲突，双口径解释空间消除
- [x] 1.2 §4.2 质量门禁表新增「场景覆盖（归档前）」检查行：openspec 行为契约的场景与具名测试映射 [必须] 可机械核对，失败处理 = 补具名测试或在测试计划声明豁免 + 理由。验证：表格渲染完整、格式与既有行一致，与「不运行程序即可判定的静态属性不充当测试断言对象」（§一）无冲突
- [x] 1.3 §3.2 新增**接口清单核对**条款：项目 [推荐] 在声明面声明接口清单；已声明的，收集方 [必须] 核对「触达 ⊇ 全集」，缺口判 `fail`（对齐 `./norms/AGENTS-deploy.md` §三镜像清单核对范式）；`report.md` [必须] 含核对段（清单数 / 触达数 / 缺口）。验证：通读确认 `counts` 五桶结构未动、缺口语义与 `invalid_skips`（跳过）不混用
- [x] 1.4 §五 新增**载体语言**通用行：systest / e2e 测试语言由项目执行载体声明决定（如共享 runner 栈），与被测应用语言解耦；[禁止] 以应用语言回填载体选择。验证：通读 §五，与既有 Java Spring Cloud 行（Spring Test 在应用 JVM 内跑 systest）无强度冲突
- [x] 1.5 更新文件元数据：「最后更新：2026-10-25」「版本：2.3」。验证：`python skills/_shared/tests/check_norms.py` 元数据检查项通过

## 2. skill 标准指针与副本

- [x] 2.1 `skills/and-feature-qualify/references/verify-standards.md` 权威表补一行指针：场景覆盖核对 → `./norms/AGENTS-test.md` §4.2；[禁止] 复制规则正文。验证：通读确认仅指针、引用含 §锚且路径可解析
- [x] 2.2 同步 `.opencode/skills/` 镜像副本（经既有 local_copy_sync 机制）。验证：`skills/` 与 `.opencode/skills/` 对应文件 diff 为空

## 3. 集成校验

- [x] 3.1 裁决设计遗留问题：andops 自身是否声明接口清单（入口动词清单 vs 记不适用），按 §六.8 Q1 归属（项目特有 → `openspec/config.yaml` context 或项目声明面），裁决结论落盘并回填 design Open Question。验证：design.md Open Question 标注已裁决 + 落点可查
- [x] 3.2 运行规范一致性检查器：`python skills/_shared/tests/check_norms.py` errors=0。验证：命令输出无 error
- [x] 3.3 归档前全量测试：`python -m pytest skills/_shared/tests skills/and-article-validate/tests -q` 与全部 shell 套件（按机器声明面注入 env）零新增失败。验证：退出码 0，既有失败记录不阻断

## Workflow follow-up

- 经 `and-feature-qualify` 固化为可合并分支（测试证据、推送分支）。
- 准出与归档由上层治理能力驱动。
