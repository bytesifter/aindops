# Tasks

## 1. 候选通道与保留集（先测后实现）

- [x] 1.1 写用例：`AM_LIB_ONLY` 之外走 `prune --scope images` 三通道优先级——① 同时给 `--candidate` 与 `PRUNE_CANDIDATES` → 以命令行为准且报告明示；② 只给 `--candidates-file`（含空行与 `#` 注释）→ 解析出全部非注释行；③ 都不给 → 候选空集记 `not_applicable`。验证：实现前三通道不存在（未知参数即 die，用例红）。
- [x] 1.2 实现：`verb_prune` 解析 `--candidate`（可重复）/ `--candidates-file` / `--keep`（可重复）；`_prune_images` 改为消费解析结果，env 降为兼容。验证：1.1 三场景全绿；`prune --scope images` 在本仓稳定输出 `not_applicable`。

## 2. 判定、删除与四态（先测后实现）

- [x] 2.1 写用例（桩 curl 模拟 registry）：① 候选 digest 被引用快照命中 → 记「仍被引用」且不发 `DELETE`；② 被 `--keep` 命中 → 同上并注明来源；③ 未被 veto 命中 → 发 `DELETE` 且事后 `GET` 复验；④ digest 解析 rc=8 → 记「已不存在」；⑤ rc=9 → 记「判据不可得」不删；⑥ 快照采集失败 → 全部候选「不应删」且不发 `DELETE`；⑦ 删除后 `GET` 仍存在 → 记「删除失败」且动词非零退出。验证：实现前 `_prune_images` 恒走「未执行」分支（用例红）。
- [x] 2.2 实现：`_prune_images` 按 D2-D5 实现（veto 三段并集 / digest 判定 / DELETE + 复验 / 四态计数 / 退出码聚合）。验证：2.1 七场景全绿；`--scope all` 下 images 与 tmp 串行且退出码按「任一失败即非零」聚合。

## 3. 规范与调用点记账

- [x] 3.1 更新 `norms/flow/AGENTS-deploy.md` §3.2 `prune` 段：补候选通道（`--candidate` / `--candidates-file` / env 兼容顺序）与 `--keep` 显式保留；判据三条不动。验证：`python skills/_shared/tests/check_norms.py .` rc=0 且该段可检出 `--candidate` 与 `--keep`。
- [x] 3.2 更新 `norms/flow/governance-standards.md`：在「应用制品清理经入口、人工确认为前提」条补「入口返回四态时 [必须] 逐态计数落报告；`not_applicable` 记事实而非跳过原因」的记账形态（判据仍指 §3.2）。验证：`check_norms.py .` rc=0；该条含「四态」与 `not_applicable` 字样。

## 4. 集成验证

- [x] 4.1 跑 `bash deploy/tests/entry-contract.test.sh` 全绿（离线组），prune 镜像面七个场景均 pass。验证：脚本汇总 rc=0。
- [ ] 4.2 目标机对真实 registry 跑 `prune --scope images --candidate <真实 ref> --dry-run`，把候选 / veto 明细 / 四态预览入验证报告；`--yes` 只在人工确认后执行。验证：报告含该节；dry-run 未发出任何 `DELETE`（可用 registry 日志侧证）。

## Workflow follow-up

- 实施发现（[Risk] ②）：项目镜像清单的声明键在当前规范 §三 未定义——本 change 报告须登记该缺口，由 master 侧台账统一处置，[禁止] 在本 change 内自造键名。
- F-53 余项（原 `closeout-reclaim-channel` tasks 6.1 / 6.2）随本 change 完成；关闭依据与验收材料写验证报告，交 master 侧关闭。
