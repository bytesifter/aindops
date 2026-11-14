# Proposal

## Why

机器指针文件 `<宿主目录>/machines/active` 的格式在 `./norms/AGENTS-deploy.md` §九 仅定义为「内容为机器名」，未定义注释语义；现网（myagent）该文件已是「3 行 `#` 注释 + 机器名」，而共享解析器 `skills/_shared/worktree_merge_check.py` 的 `_machine_pointer` 按「strip 后单行」读取，对该形态每轮报「机器指针畸形（非单行）」note——注释写入与单行解析的矛盾是**现网并存**的规范缺口与实现缺口。

## What Changes

- 定格式为**容忍注释**（而非禁止注释）：`norms/AGENTS-deploy.md` §九 定义文件格式——`#` 开头行为注释 [推荐]（用于说明指针含义），其余内容 [必须] 为唯一非空行（机器名）；[禁止] 出现多个非空行。
- `skills/_shared/worktree_merge_check.py` 的 `_machine_pointer` 解析改为：忽略 `#` 注释行后取唯一非空行；空 / 全注释 / 多个非空行仍报「机器指针畸形」note（fail-open 语义不变）。
- `skills/_shared/tests/test_worktree_merge_check.py` 配套测试更新：带注释形态解析出机器名且无 note；单行无注释（andops 现状）兼容；多非空行仍报畸形。

## Capabilities

### New Capabilities

（无——本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），本 change 为规范条文 + 共享工具的纯文档与工具变更，无 spec 级行为变化；`.openspec.yaml` 已设 `skip_specs: true`。）

### Modified Capabilities

（无，理由同上。）

## Impact

- `norms/AGENTS-deploy.md`：§九 机器指针条目补文件格式定义（格式主题单一权威仍在 §九，不另立文件）。
- `skills/_shared/worktree_merge_check.py` + `skills/_shared/tests/test_worktree_merge_check.py`：解析器行为变更 + 配套测试；`machine_pointer` 字段输出值语义不变（仍是机器名）。
- 兼容性：单行无注释（andops 现状）继续合法；带注释（myagent 现状）不再报 note；消费方无需改动。
- myagent 侧现存的注释文件无需改写，注释内容（指针含义说明）的信息价值保留。
