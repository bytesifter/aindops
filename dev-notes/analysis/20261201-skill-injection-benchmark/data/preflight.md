# Preflight 证据（headless 运行前）

- 时间：20261201-213649
- patch：`D:\code\andops-bench\headless.patch.local.yml`
- 临时工作根：`D:\code\andops-bench\_preflight\20261201-213649`
- session：`session-edafc988-e5d8-48bd-8d80-c1105612ed1b`
- session 日志：`C:\Users\nixgn\.dsh\sessions\--D-code-andops-bench-_preflight-20261201-213649-repo--\session-edafc988-e5d8-48bd-8d80-c1105612ed1b\session.v4.jsonl.zstd`
- 结论：**全部通过**
- 冻结 commit：1dae8172b8b557c2f4ab0c200adb0f0304744a1a

| # | 检查项 | 结果 | 细节 |
|---|---|---|---|
| 1 | headless 技能注入 | PASS | rc=0 session=session-edafc988-e5d8-48bd-8d80-c1105612ed1b err= |
| 2 | 首轮注入计数 | PASS | turn/start=1 injections={1: 1} |
| 3 | 外置目录技能发现 | PASS | catalog_len=1350 has_explore=True has_andops=False |
| 4 | 无父级 AGENTS 注入 | PASS | agent-instructions=False |
| 5 | 续接不重注 | PASS | rc=0 turn/start=2 injections={1: 1} |
| 6 | 二次注入不去重 | PASS | rc=0 turn/start=3 per_turn={1: 1, 3: 1} counts={'openspec-explore': 2} |
| 7 | 无人值守写入 | PASS | rc=0 probe_exists=True err= |
| 8 | openspec init/root | PASS | init_rc=0 root=D:\code\andops-bench\_preflight\20261201-213649\openspec-init |

> 说明：本预检只验证 harness 前置能力，不产生主矩阵数据。
- 主矩阵冻结 commit（pilot #1 修复后）：97ec9e6ed7fad47ec4894f19524b1589790b4373
- 主矩阵运行 commit（端点解析修复后）：a0e93ab6b952c70b6e54115a9894d1bf0939e874
