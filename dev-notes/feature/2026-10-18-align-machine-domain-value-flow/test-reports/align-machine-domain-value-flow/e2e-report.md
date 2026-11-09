# 端到端测试报告 align-machine-domain-value-flow

- 时间：2026-10-17
- 应用：andops
- 分支：游离 HEAD（opencode 沙箱 worktree，未具名分支）
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：0（真机端到端未执行：无目标测试环境）
- 通过：0
- 失败：0
- 结论：未执行（部署链未触发）；本节代之记录**闭环门禁**结果

## 闭环门禁

| 门禁 | 命令 | 结果 |
|------|------|------|
| 6.1 副本同步 | `check_skill_copy_sync.py` | 通过（0 处不一致） |
| 6.2 规范体系自检 | `check_norms.py .` | 通过（9 类判定全绿） |
| 6.3 声明面键 | `check_declaration_keys.py` | 通过（0 缺失） |
| 6.4 change 校验 | `openspec validate align-machine-domain-value-flow` | `is valid` |
| 6.5 残留复核 | grep（下节） | 见下 |
| 6.6 与并行 change 重叠 | 文件清单比对 | 有交集，已记明处置（下节） |

## 6.5 残留复核

判定口径：机器域**版本字面量**与**落点默认值**不得再出现于 `skills/and-machine-manage/**` 与 spec 正文（`machine` 段引用处除外）。

| 字面量 | 残留位置 | 判定 |
|--------|----------|------|
| `v1.37.0` / `v3.32.2` / `v4.3.0` / `v0.20.0` / `v0.0.37` | 仅 `norms/agents-defaults.yaml` | ✓ 单点 |
| `10GB` / `336h` | 仅 `norms/agents-defaults.yaml` | ✓ 单点（原 `configure-buildkit.sh` 注释复述已改指针） |
| `registry:2` / `joxit/docker-registry-ui:latest` | 仅 `norms/agents-defaults.yaml` | ✓ 单点（原 `configure-runtime.sh` 注释内的描述名已改） |
| `/var/cache/andops-prep` / `/srv/registry` | 仅 `norms/agents-defaults.yaml`（`/var/cache/andops-prep` 另见于 `tests/floor.test.sh` 夹具） | ✓ 脚本内副本已删 |
| `223.5.5.5` | `norms/agents-defaults.yaml` + `tests/machine-env-prefix.test.sh` | ✓ 后者为测试夹具 |
| `rancher/local-path-provisioner` | `agents-defaults.yaml` + `configure-k8s.sh` / `prepare-k8s.sh` + 3 个测试 | **保留**：这是**镜像路径**的一部分（随 `${LPP_VERSION}` 拼装），不是可迭代默认值；本 change 未把它当版本键处理 |
| spec 正文具体数值 | 无 | ✓ `specs/and-machine-manage/spec.md` 不含 GB / 天数等内联数值，只指向 `agents-defaults.yaml.machine` |

`REGISTRY_UI_IMAGE` 的 `:latest`：已登记为**独立缺陷**（`proposal.md` 非目标），本 change 只把它**搬进** `agents-defaults.yaml` 保持原值，未修 → ✓ 符合「只登记不修」。

## 6.6 与 `align-machine-image-reclaim-guard` 的交集与处置

`align-machine-image-reclaim-guard` 当前 0/18（未实现，位于另一 worktree）。文件清单比对结果：**有交集**。

| 交集文件 | 本 change 的改法 | 对并行 change 的影响 / 处置 |
|----------|------------------|------------------------------|
| `scripts/lib/floor.lib.sh` | `fl_owner_of` 由「内置路径兜底归类」改为「落点缺失即判据不可得」 | 该 change 若扩展归类逻辑，须基于新的 fail-safe 语义；实现时**重跑其测试**，不得恢复内置路径 |
| `scripts/act/act.sh` | 转发点改为复用 `am_machine_env_prefix` | 该 change 若新增动作分支，沿用现有前缀调用即可，无冲突 |
| `scripts/observe/observe.sh` | 同上（`ANDOPS_HOME` / `CACHE_DIR` 改必须注入） | 其只读分析若读 `CACHE_DIR`，须假定值必到（已由前缀保证） |
| `references/machine-standards.md` | §三 新增「键集与默认值落点」「禁止脚本自带字面默认」「两条转发链」「画像键归本面」四条 | 其若有 §四.6 相关表述，须与本 change 的口径对齐（不得再写内置默认值） |

**处置**：两个 change **主题不相交**（值来源 vs 回收守卫），但**同文件不同区域**。本 change 先落地（其实现尚未开始），并行 change 实现时须 rebase 到本 change 之后，并重跑 `floor.test.sh` / `machine-env-prefix.test.sh`。

## 备注

- 真机端到端（部署到测试机 → 供给 → 就绪判定）未执行；按 `./norms/AGENTS-deploy.md` §七 记为「未执行」，首次真机供给时由「缺失即硬失败」的提示兜住未注入键。

## 本轮准出复核（and-feature-qualify · 2026-10-17）

- 环境层适用性：`.opencode/andops.yaml` 声明 `env: "skip"` → 记「**未执行（不适用：已声明 skip）**」；本仓为规范 / 工具仓，无部署产物、无目标测试环境。
- 闭环门禁本轮重跑：`openspec validate align-machine-domain-value-flow` → valid（0 issues）；`check_norms.py .` → exit 0（errors 0 / warnings 0）。
- 结论：未执行（不适用：已声明 skip）；上表「6.6」交集处置结论不变。
