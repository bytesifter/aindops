## Why

Change 1（`tighten-norm-markers-and-facts`）把模态标记从四档收敛为三档并升级了校验脚本 #11，但**漏改了审计 skill 的判定说明书**：`skills/audit-norms/references/audit-dimensions.md` ⑦ 仍写四档 `[参考]` 与旧「加粗模态」措辞。结果是审计 skill 的文档与它审计的规范（`AGENTS.md` §六.3）不一致——一个审计一致性的工具，自己的文档带着漂移。功能层无影响（脚本 #11 已是三档），但说明层与自洽层受影响，需对齐。

## What Changes

- `skills/audit-norms/references/audit-dimensions.md` ⑦ 改为**指针式**：不再枚举标记清单，改为「模态标记是否符合 `AGENTS.md` §六.3（当前三档 `[必须]`/`[禁止]`/`[推荐]`）；是否存在用加粗承担模态」，并注明由脚本 #11 / #14 判定。
- 重新执行 `skills/audit-norms/sync.sh`，使部署副本 `~/.config/opencode/skills/audit-norms/` 同步。
- 顺带核对 skill 内其它位置无四档 / `[参考]` 残留。

## Capabilities

（无——skill 判定说明书与规范对齐，判定行为不变；按 `AGENTS.md` §六.9，本变更 `.openspec.yaml` 设 `skip_specs: true`）

## Impact

- `skills/audit-norms/references/audit-dimensions.md`
- 部署副本 `~/.config/opencode/skills/audit-norms/`
- 不改规范正文（§六.3 已由 Change 1 定稿）、不改校验脚本、不改任何代码
