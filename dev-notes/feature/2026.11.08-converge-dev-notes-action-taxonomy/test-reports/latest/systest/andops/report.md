# systest 层测试证据 —— andops

- status: **pass**
- code_fingerprint: `c581ff1`
- counts: cases=100 passed=93 failed=0 errors=0 skipped=7

## 执行环境

本机直跑（执行环境：Windows 11 + Git Bash + Python/Node 本机工具链；目标机集群链未就绪，契约测试集群段 7 项按文件自身约定显式 SKIP，全量复跑归 admit master 集成验证承载）

## 命令与结果

- `bash deploy/tests/entry-contract.test.sh`（Git Bash）→ pass=93 fail=0 skip=7
- SKIP 7 项 = (1)(2)(3)(5r)(6)(6d)(6i) 目标机集群链（需 kubectl），均带文件内约定理由，invalid_skips=0
