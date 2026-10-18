# 单元测试报告：add-andops-install-registry-and-update-all

- **层**：单元（本地，无外部服务）
- **命令**：`npm test`（先 `npm run build`，再 `node --test test/args.test.mjs test/agents.test.mjs test/installs.test.mjs test/opencode.test.mjs test/cli.test.mjs`）
- **用例数**：50
- **通过**：50
- **失败**：0
- **跳过**：0
- **覆盖率**：未测量（未配置覆盖率工具）
- **关键风险**：Windows 短路径（8.3）与 `realpath` 长路径差异已由 `findInstall` 内的二次规范化覆盖；git 不可用时脏检测按设计降级为警告，非本层断言。

## 明细

| 文件 | 用例数 | 结果 | 覆盖 |
|------|--------|------|------|
| `cli/test/args.test.mjs` | 13 | 13 passed | `update all` 提示、init 拒绝批量/dry-run/json/force-agents、`--skip-worktrees` 依赖 `--all`、list/forget 拒绝 `--no-register`、未知参数/命令、合法组合、`--` 位置参数、缺值、布尔 `=`、多余 positional、help/version、`-y` |
| `cli/test/agents.test.mjs` | 11 | 11 passed | BOM/CRLF/尾随空白/尾空行等价；legacy 结构；模板渲染；create/noop/refresh/blocked/无哈希/legacy/force/skip |
| `cli/test/installs.test.mjs` | 15 | 15 passed | 缺失=空、空登记、非法 JSON、非法版本/条目、upsert 保留 `registeredAt`、touch、remove、remove 未匹配不建文件、重复项去重、路径规范化、`ANDOPS_HOME`、并发 upsert、stale lock、原子写失败无半文件、预检、`findInstall` |
| `cli/test/opencode.test.mjs` | 11 | 11 passed | `isInstalled` 判据、linked worktree、init 写入与哈希、plan 只读、apply 刷新、blocked 保留旧哈希、partial、plan 后用户改 AGENTS 降级、prune 边界、声明面/机器面、源仓库 skip |

## 结果

`npm test` 构建通过，50 个单元用例全部通过，失败 0、跳过 0。

**最后更新**：2026-10-18
