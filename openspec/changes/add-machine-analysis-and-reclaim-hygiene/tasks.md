# Tasks

## 1. 入口修复与声明面对齐

- [x] 1.1 修 `skills/and-machine/scripts/machine.sh`：分派 `reclaim/*.sh` / `provision/*.sh` 时透传 `--machine` 与 `--repo`（当前只转发 `extra`，丢弃两者）。验证：在 andops 仓库根运行 `bash skills/and-machine/scripts/machine.sh reclaim --tier orphans --machine 101`（不加 `--yes`），应到达确认门禁 / 只读发现段，且**不再**报 `[ERROR] 未读到 active`。
- [x] 1.2 修 `skills/and-machine/scripts/lib/common.sh` 的 `am_machine_name`：优先读 `.opencode/machines/active`（与 `norms/AGENTS-deploy.md §九` 声明面一致），`.opencode/andops.yaml` 的 `active` 仅作回退。验证：临时置 `andops.yaml` 无 `active` 时，`am_machine_name` 仍返回 `101`（可用 `bash -c '. lib/common.sh; am_machine_name <root>'` 断言）。

## 2. 分析层 `analyze`（只读）

- [x] 2.1 新增 `skills/and-machine/scripts/analyze/`：L0 采集（ssh 取数：写地点占用 / systemd / kubectl / nerdctl / registry catalog / buildkit `du`）+ L1 分析指令（AI 判定「域→类型→建议原语」，产出候选清单）。`machine.sh analyze [--machine <名>] [--json]` 接线。验证：`bash skills/and-machine/scripts/machine.sh analyze --machine 101 --json` 输出合法 JSON，且对 `101` 能列出 `/root/andops-monitor`、`/root/k8s-prep`、`/root/monitor-prep`、`/var/lib/buildkit` 四类候选。
- [x] 2.2 在 `machine-standards.md` 写入**域判定函数**（git / 应用 / 机器〔基线 / 中间物 / 缓存 / 无主 / 脏〕）与**未归类停下**规则。验证：以 `101` 分析跑通，应用对象（如 `/root/myagent`、带 tag 应用镜像）只进**只读清单**、不进机器域候选。
- [x] 2.3 断言 `analyze` **只读**：分析路径全程不发写动作。验证：对 `101` 运行前后 `git`/文件系统快照无变化，且脚本内无 `rm`/`kubectl apply` 等写命令（grep 断言）。

## 3. `hygiene` 档（机器自建中间物）+ 供给卫生

- [x] 3.1 新增 `skills/and-machine/scripts/reclaim/hygiene.sh`：清**白名单**机器自建章（`/root/andops-*`、`/root/*-prep` 等显式清单），经 `machine.sh reclaim --tier hygiene --machine <名> [--yes]`，破坏性须确认。验证：对 `101` 以 `--yes` 执行后，白名单目录消失、白名单外路径（如 `/root/.kube`、`/root/.ssh`）不受影响；重复执行幂等。
- [x] 3.2 供给卫生：`scripts/provision/configure-monitor.sh` 与 `configure-k8s.sh` 在其 `STAGE_DIR` 用完处 `rm -rf`（对齐 `configure-buildkit` / `configure-helm` / `configure-runtime`）。验证：对 `101` 重跑相应 configure 段后，`/root/andops-monitor`、`/root/andops-k8s` 不再残留，且监控 / 集群仍就绪。
- [x] 3.3 更新 `references/machine-standards.md`：`§五` 切开"运行态基线（保留）"与"一次性中间物（可清）"，并登记 `hygiene` 档与白名单口径。验证：`grep` 确认 §五 含两类切分；`python skills/_shared/tests/check_norms.py`（若适用）通过。

## 4. `buildcache` 档 + `buildkitd` GC 策略

- [x] 4.1 新增 `skills/and-machine/scripts/reclaim/buildcache.sh`：经 `buildctl prune --keep-storage 10240 --keep-duration 336h --format '{{json .}}'`（[禁止] `rm -rf /var/lib/buildkit`），走 `machine.sh reclaim --tier buildcache --machine <名> [--yes]`。验证：对 `101` 执行后 `buildctl du` 的 Total 由 ~13.21GB 下降至 `max(10GB, 近14天)` 量级；重复执行幂等。
- [x] 4.2 改 `scripts/provision/configure-buildkit.sh`：写 `/etc/buildkit/buildkitd.toml` 的 `[[worker.oci.gcpolicy]]`（`maxUsedSpace="10GB"` / `keepDuration="336h"`）并幂等重载 buildkitd。验证：对 `101` 重跑后该文件含策略、`systemctl is-active buildkitd` 仍 active；`buildctl du` 在后续构建后受上限约束。
- [x] 4.3 在 `references/machine-standards.md` 写入**清理层原语映射**（fs 删除 vs 组件语义操作）与"构建缓存经组件 GC 接口、[禁止] 直删底层数据目录"的红线。验证：`grep` 确认映射表与原语红线在标准内。

## 5. `SKILL.md` 与命令面文档

- [x] 5.1 更新 `skills/and-machine/SKILL.md`：义务加"分析（只读）"；脚本表加 `analyze/` 与 `reclaim/{hygiene,buildcache}.sh`；入参补 `analyze` 与 `--tier` 新档。验证：`SKILL.md` 正文含 `analyze` / `hygiene` / `buildcache`，且篇幅仍 ≤500 行。
- [x] 5.2 同步 `.opencode/skills/and-machine/**` 与 `.opencode/commands/and-machine.md` 副本的命令描述（`and update` 或手动镜像）。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 通过（源与副本一致）。

## 6. 集成校验（只读 · 不触发实际清理）

- [x] 6.1 运行 `openspec validate add-machine-analysis-and-reclaim-hygiene` 并确认通过。验证：命令 exit 0。
- [x] 6.2 对 `101` 跑只读就绪判定 `bash skills/and-machine/scripts/checks/check.sh --machine 101`，确认全 PASS（改动未破坏机器就绪）。验证：check 输出无 FAIL。
- [x] 6.3 复核边界：`analyze` 的应用域清单只读、`hygiene`/`buildcache` 不影响运行态基线与应用对象。验证：以 `101` 的 `analyze` 输出与执行记录逐项核对，应用域对象零写动作。
