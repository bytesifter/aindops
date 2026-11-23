# Tasks

## 1. 边界表主体（随包契约）

- [x] 1.1 落 `skills/_shared/references/host-boundary.md`：三件套表头法默认值表 + 六列动作类别 + 宿主触达区 6 行逐格（local-worktree / feature-branch / session top-level / child-session 预留行 / scheduled-trigger / subagent 编排）+ 非触达区逐行零例外确认 + 宿主能力实况表（带「核对于治理轮」注记）+ 分工声明（策略参数禁止进表）。验证：文件落盘；触达区 + 非触达区行数与 A 表 `object_type` 清单逐一可对（grep 断言行名），child-session 行带「F-151 落地后生效」预留注记
- [x] 1.2 行集守卫断言（design D4/D5：新增 `check_host_boundary_rows.py` 或并入 `check_lifecycle_object_list.py`，按侵入面定；两态守卫——当前按 A 表闭集 + child-session 豁免，F-151 合并后摘豁免）。验证：人为删边界表一行跑守卫红、恢复后绿（自证双向），随包测试套件无回归

## 2. 指针回写（单一权威）

- [x] 2.1 `docs/architecture/compatibility.md` §4「模型 / 工具」行展开为指针 + 触达区摘要（只列行名不加判词）。验证：§4 含 `skills/_shared/references/host-boundary.md` §锚指针；摘要行名与全量表触达区一致（人工比对或 grep）
- [x] 2.2 `skills/_shared/references/lifecycle-object-contract.md`：A 表 `authority` 列、B 表 `executor` 列增边界表 §锚指针注记（不复制正文）。验证：`python skills/_shared/tests/check_lifecycle_object_list.py` 既有断言全绿；表头注记含边界表 §锚

## 3. 分发面与全量校验

- [x] 3.1 刷新 `.dsh/skills/` 分发副本（copy-sync 机制，`test_local_copy_sync.py` 为其测试锚）。验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0
- [x] 3.2 收口守卫套件全量跑一轮（`check_norms.py` / `check_docs.py` / `check_contracts.py` / `check_skill_contracts.py` / `check_skill_residue.py` 等按 `_shared/tests/` 收口清单）。验证：本 change 新增面全绿（18 checker rc=0 + `check_norms.py <仓库根>` 0 违规 + 关键单测 63 passed）；新增文件页脚含「最后更新 / 版本」元数据。**存量记因**：`check_lifecycle_object_list.py` 报 17 处红——全部指向 `dev-notes/feature/2026.11.22-docs-restructure/lifecycle.json` 存量实例数据（lifetime 失配 + `next_action="-"`），master 树同态复现（非本 change 引入），收尾时提请台账登记另立修复项，[禁止] 在本 change 内改动历史迭代证据数据

## Workflow follow-up

- 归档前按迭代流程产出测试证据（分层测试 + summary.json），台账 D-31 关闭随 admit 归档复核。
- 下游 F-95 / F-151 / D-19 依边界词汇展开；F-151 合并时摘 child-session 豁免并复跑守卫。
