# 环境盘点单源 dry-run（2026-11-13）

## 结论

- 单源契约已落地：`and-worktree-audit` 为环境盘点唯一能力；`and-env-tidy` 委托盘点；`and-feature-discard` 消费盘点报告。
- `test_env_inventory_contract.py` 3/3 通过；`check_skill_contracts.py` 0 命中。
- 真实 dry-run 受宿主限制记 `not_executed`：本机无 `opencode`，`worktree_inventory.py` 返回 `projectID=""`、`project_id_source=db-failed/api-failed`、退出 1（降级源，不静默当空集）。

## dry-run 命令与事实

```bash
python skills/_shared/worktree_inventory.py --project andops --master-dir . --json
```

- `changes` 读到 3 个 in-progress change（`define-andops-2x` / `closeout-chain-gaps` / `add-dsh-state-reader`）；
- `project_id_source` = `db-failed: command not found` + `api-failed: command not found`；
- 退出码 1。按 `inventory-contract.md` 降级记法，正式盘点需在具备 opencode 面的宿主执行。

## 后续

- 在具备 opencode 面的机器上重跑同一命令，产出正式环境盘点报告后，再交 tidy/discard 消费。
- 本 dry-run 不改变单源契约结论；仅记录宿主限制。

**最后更新**：2026-11-13
**版本**：2.0
