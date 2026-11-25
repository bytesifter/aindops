# Tasks

## 1. 注释与互指

- [x] 1.1 改 `norms/defaults/agents-defaults.yaml` `hosts` 段注释：读者只写 `declaration_root.py` / `declaration_root.sh`；注明 `cli/src/hosts.ts` 的 `HOST_PROFILES` 是另一份权威（装配面布局）。
- [x] 1.2 `cli/src/hosts.ts` 头注补「本表 = CLI 装配面 profile 唯一权威；声明面根候选目录见 `norms/defaults/agents-defaults.yaml` `hosts` 段」。
- [x] 1.3 `cli/README.md` 增一句互指（装配面 profile 权威 vs 声明面根候选目录）。
- [x] 1.4 验收：`norms/defaults/agents-defaults.yaml` 中 `cli/src/hosts.ts` 读取断言 0 命中；`cli` 构建与测试全绿（注释改动不影响行为）。
