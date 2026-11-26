# 迭代测试计划：2026.11.25-evidence-reclaim-chain

- 分支：feature/evidence-reclaim-chain
- 批次：2026.11.25

## 覆盖取舍

- 本轮改的是**部署入口**（`deploy/deploy.sh` 的 `prune` / `recycle` / `test` 三动词面）+ **核心契约**（evidence / reclaim / safety / report）+ **报告校验器** + **准出提交纪律**，风险在删除路径与证据落点，因此三层都要真机证据，不按文档迭代豁免（覆盖 R-1..R-8）。
- `e2e` 复用部署域全动词演练（`build → up → check → smoke → recycle ×2`），并把 F-100 / F-61 的真机动作作为附加证据附录。
- `static` 按 `deploy/project.yaml` 声明的 `shell-syntax` 执行，不另设检查。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "改入口断言与本轮新增脚本（check_stray_files / worktree_shell_clean），unit 层须绑指纹验证两被测单位（andops / cli）"
  - layer: systest
    stance: needed
    reason: "契约测试组 (19) EV_ROOT / (20) prune tmp / (21) reclaim-stale 属系统内层，须在目标机按同一入口执行"
  - layer: e2e
    stance: needed
    reason: "改动触及 recycle / prune / test 三动词，e2e 全动词演练覆盖链路与两次幂等回收"
```

## 通过标准

- unit：`test --layer unit` 产两被测单位（andops / cli）`summary.json`，`status=pass`，代码指纹前 7 位 = 本轮 HEAD。
- systest：`test --layer systest` 产 andops 一份同形证据；契约测试组 (19)(20)(21) 全绿（29 条断言）。
- e2e：`test --layer e2e` 产整项目一份证据，链路含 `recycle` 两次幂等，`status=pass`。
- static：`shell-syntax` 执行并落 `test-reports/latest/checks/shell-syntax.json`，rc=0。
- 真机附加（证据附录）：F-100 `prune --scope tmp` dry-run → `--yes` → dry-run 清单递减；F-61 逐 pod 依据 + `--reclaim-stale` 回收 + 健康 Job 复验拒收。
