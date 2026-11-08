# unit 层测试证据 —— cli

- status: **pass**
- code_fingerprint: `c581ff1`
- counts: cases=100 passed=100 failed=0 errors=0 skipped=0

## 执行环境

本机直跑（执行环境：Windows 11 + Git Bash + Python/Node 本机工具链；目标机集群链未就绪，契约测试集群段 7 项按文件自身约定显式 SKIP，全量复跑归 admit master 集成验证承载）

## 命令与结果

- `npm test`（cli/，tsc build + node --test 七个测试文件）→ tests 100 / pass 100 / fail 0
