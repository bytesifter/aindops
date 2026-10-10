# 身份词收敛 · grep 证据

任务 4.1：记录「部署身份词」从 `seed / seed 派生 / --seed` 收敛为 `分支 / 分支派生 / --branch` 的改前 / 改后证据。

## 改前（seed 身份词残留）

- `skills/and-discard/SKILL.md`：`seed 派生` ×3（description / 执行入口 vs 操作对象段 / 目标段）
- `skills/and-discard/references/discard-standards.md`：`目标机 seed 派生`（§一）、`seed 派生`（§三 丢失清单）、`recycle --seed <分支>`（§四 删除序列）、对象清单表两处 `seed 派生` + `--seed`、相关文件行
- `skills/_shared/templates/governance-report.md`：`seed 三对象`（变更日志行）
- `docs/ops-skills-manual.md`：`seed 派生` ×2（line 40 / line 88）

## 改后（复查命令与结果）

```powershell
Get-ChildItem norms,docs,skills -Recurse -File -Include *.md |
  Select-String -Pattern "seed 派生|seed 三对象|--seed"
```

结果：**空（0 命中）**。

## 保留（非身份词，刻意不动）

- 播种语义的 `seed` 动词 / `SEED_DEFAULTS` / `SEED_MODEL` 等在**外仓 myagent** 的 `deploy/deploy.sh`，不在本仓，本 change 不涉。

## 副本一致性

`python skills/_shared/tests/check_skill_copy_sync.py` → `[4.4] 副本同步：0 处不一致`（EXIT=0）。
