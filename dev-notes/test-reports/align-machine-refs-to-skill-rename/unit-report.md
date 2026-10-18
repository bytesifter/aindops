# 单元层测试报告 —— align-machine-refs-to-skill-rename

> 对象：新守卫 `skills/_shared/tests/check_skill_self_ref.py`（+ 其单测）、`and-machine-manage` 的 6 个测试（路径改为自推导）、两个在飞 change 的引用对齐、`machine-standards.md` §4.9。
> 编排机：Windows（Git for Windows bash `5.3.15`）+ Python；日期：2026-10-18。

## 用例与结果

| 项 | 方法 | 用例数 | 通过 | 失败 |
|----|------|-------|------|------|
| 新守卫·真实仓 | `python skills/_shared/tests/check_skill_self_ref.py` | 1 | 1（0 命中） | 0 |
| 新守卫·单测（正例 / 反例 / 豁免 / 真实仓薄封装） | `pytest skills/_shared/tests/test_check_skill_self_ref.py` | 9 | 9 | 0 |
| 6 个测试（改名免疫后全绿） | `bash skills/and-machine-manage/tests/*.test.sh` ×6 | 6 | 6 | 0 |
| 全量脚本语法 | `bash -n`（`skills/**` + `.opencode/skills/**` 的 `*.sh` / `*.env`） | 66 | 66 | 0 |
| 改名残留探测 | `python skills/_shared/tests/check_skill_residue.py`（I1/I2） | 1 | 1（0 命中） | 0 |
| 规范一致性 | `python skills/_shared/tests/check_norms.py .` | 1 | 1（errors=0, warnings=0） | 0 |
| 契约 | `openspec validate`（本 change + 两个在飞 change） | 3 | 3 | 0 |
| 在飞 change 旧名残留 | `grep` ×2（declare / align） | 2 | 2（0 / 0） | 0 |

**合计：用例 89，通过 89，失败：0。**

## 覆盖率

- **红灯→绿灯可复核**：改动前守卫报 **9 处命中**（6 文件），其中 `registry-ui-surface.test.sh` 与 `prepare-configure-contract.test.sh` **实测双红**；改动后 **0 命中**，两个测试恢复绿。
- **守卫自身的正反例齐备**：自推导写法不报；写死自身 / 写死 `.opencode` 镜像 / 跨 skill 三种写死形态**均被拒**；非 `tests/` 脚本、`_shared` 目录、非 `.test.sh` 后缀三种**豁免**成立；真实仓薄封装随源修复一并转绿（9/9）。
- **6 个测试的内部断言**：`floor` 13/13 · `invariants` 11/11 · `image-name-align` 3/3 · `provision-dag` 3/3 · `registry-ui-surface` 8/8 · `prepare-configure-contract` 6/6。
- **契约层**：两个在飞 change 的旧名残留归零，`declare` 的「Archive would refuse this delta」警告消除。

## 关键风险

1. **[中] `check_skill_copy_sync.py` 预期红（11 处）** —— 两个不同成因：① 未解 merge 冲突（`and-machine-manage/SKILL.md`，先存）；② 本 change 改了源侧而未跑 `and update`（`.opencode/` 副本再生按 `design.md` 非目标归 `and update`）。收口阶段消除。
2. **[低] 守卫射程有限** —— 仅 `skills/and-*/tests/*.test.sh`；`.py` 用例里以假名做的断言夹具、非 `tests/` 脚本不在内（已在 `design.md` D2 记为已知覆盖边界）。
3. **[低] `observe-readonly.test.sh` 行为层耗时** —— 需对 `101` 连跑两次完整观测，本轮后台跑通（`PASS 行为：两次观测对象集合一致`）；耗时特性非本 change 引入。
4. **[低] 本 change 修改了两个"已 complete"的 change 产物（16 处）** —— 理由见 `proposal.md` / `design.md` D3：不改则二者无法归档（硬失败已证）。

## 合并后复跑（本轮准出，2026-10-18）

> 依据「先合再验」：下列为**同步主干后**（merge `96978ed`）在合并后内容上的复跑结果；上文原始记录保留。

| 项 | 结果 |
|----|------|
| `and-machine-manage` 6 个测试 | 全绿（floor 13/13 · image-name-align 3/3 · invariants 11/11 · provision-dag 3/3 · registry-ui-surface 8/8 · prepare-configure-contract 6/6） |
| `skills/_shared/tests` 套件（pytest） | **84 passed** |
| 全量 `bash -n`（skills + `.opencode/skills`） | 66 / 0 失败 |
| 守卫 | 自引用 0 命中 · 残留 0 命中 |
| 规范一致性 | `check_norms` errors=0 warnings=0 |
| 副本同步 | `check_skill_copy_sync` 0 处不一致（`and update` 再生后） |
| 契约 | `openspec validate` ×3 全 valid |

**合计（合并后复跑）：失败：0。**

> 本层共 7 个测试：第 7 个 `observe-readonly`（真机只读性）首跑 FAIL（共享目标机上的并发写者）→ **复跑 PASS**；本层**终态 7/7 PASS**。详见 `dev-notes/test-reports/declare-registry-ui-surface/merge-resolution.md` §六。

**最后更新**：2026-10-18 ｜ **版本**：1.2
