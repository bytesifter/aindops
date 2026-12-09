# Tasks

## 1. 扫描面与豁免实现（`worktree_merge_check.py`）

- [x] 1.1 工件清单由目录枚举取得（限 `proposal` / `design` / `tasks` 命名），不再写死三件。验证：既有 change 扫描结果与改前一致（对比 `machine_pinning.items` 数与内容）
- [x] 1.2 增加 `openspec/specs/**/*.md` 扫描（目录存在时才扫）。验证：本仓（无 specs）输出与改前一致；临时 fixture 造 specs 时出条目
- [x] 1.3 豁免声明化：读 `.openspec.yaml` 的 `machine_scope: pointer` 优先整条豁免，`exempted_changes` 记 `via: "declaration"`；名字正则兜底记 `via: "name"`。验证：`fix-machine-115` 若声明则 `via` 为 declaration；未声明时 `via` 为 name

## 2. 单测

- [x] 2.1 新增 fixture 用例覆盖四条路径：specs 命中、dated 标注、声明豁免、正则兜底。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿且新用例计数 ≥4
- [x] 2.2 兼容性用例：无 specs 目录、无 `.openspec.yaml` 的老 change 不报异常且行为与改前一致。验证：既有用例全绿

## 3. 规范正文

- [x] 3.1 `norms/flow/AGENTS-deploy.md` §九 口径扩到 `openspec/specs/**` 持久条目：写具体机名须附日期（历史事实），否则写机制表述；指针迁移主题持久条目无需豁免（写机制即可）。验证：grep 「持久条目」「附日期」「机制表述」命中
- [x] 3.2 补声明面说明：change `.openspec.yaml` 的 `machine_scope` 键、`via` 标记的消费面。验证：grep `machine_scope` 与「名字兜底」命中；与 §九 三态措辞一致（人工复核）

## 4. 收尾

- [x] 4.1 守卫回归。验证：`check_norms.py .` `rc=0`；`check_skill_contracts.py` 不新增命中（存量 2 处旧名在 master 基线同红）；`test_worktree_merge_check.py` 全绿
- [x] 4.2 change 校验。验证：`openspec validate "extend-machine-pin-scope" --type change` `rc=0`

## Workflow follow-up

- 与另一迭代的 openspec 准入判据裁决对齐：本 change 只落 `machine_scope` 单键，代码注释留接口；若该迭代另立通用声明机制，再单独迁移。
- `aind-feature-assess` 的 `machine_pinning_judgment` 映射不变，多一个 `via` 字段可读；准出 / 准入按项目流程执行。
