# 迭代需求：2026.11.30-rename-aindops-surface

- 分支：dsh-b04e8bb3-1166
- 批次：2026.11.30

## 需求清单

- R-1 28/28 skill 前缀 `and-*` → `aind-*`（目录 / frontmatter / references / 命令面 / 副本）。
- R-2 CLI 命令 `and` → `aind`（bin / 测试 / 文档 / 目标项目脚本报告），旧命令不保留。
- R-3 项目文件 `.andops-manifest.json` → `.aindops-manifest.json`；`.andops-norms.json` 删除；`~/.andops` → `~/.aindops` 并删除旧根（备份）。
- R-4 `aind upgrade` 一次性迁移（dry-run / 备份 / 守恒 / 幂等 / 报告），下一版移除。
- R-5 活跃面零旧名、旧名入台账、历史面不回改；checker / CLI 测试全绿。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 28 个技能是用户直接调用的能力面；旧前缀与产品名不一致 |
| R-2 | P0 | CLI 命令是安装 / 更新入口；不保留旧命令是用户裁决 |
| R-3 | P0 | 项目文件是装配面协议；旧名残留会让新旧 CLI 分叉 |
| R-4 | P0 | 无一次性迁移会打断存量项目与在途证据 |
| R-5 | P1 | 守卫防回流；历史面保护审计一致性 |

## 判据摘要

- R-1：`skills/` 28 个 `aind-*`、0 个 `and-*`；`check_skill_contracts` 0 命中。
- R-2：`aind --version` 0.4.0；`npm test` 125/125；活跃面 `and <verb>` 零命中。
- R-3：目标项目无旧声明 / 旧清单 / 旧 norms 台账；`aind list` 正常。
- R-4：`aind upgrade --dry-run` 零写入；`--yes` 迁移后旧面删除；二次 `already-migrated`。
- R-5：checker 套件全绿；`retired-names` 28 条；历史面文本不变。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| myagent / myllm-example / mynewapi / myknowledge / myAiInfra / worknotebook / opencode-plan-mate / ops-tools | `and ...` 业务脚本调用点改 `aind ...`（升级报告已列） | 是 | 各仓 follow-up |
| AINDops 发布面 | `@aindops/cli` 0.4.0 发布 / 旧包 deprecated | 是 | D-03 发布域 |
