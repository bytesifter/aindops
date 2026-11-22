# Design：副本同步在 git 侧可见

动机见 `proposal.md`「Why」；本文件只写「怎么改」。

## Context

- 写入点只有一处：`local_copy_sync.py:97` 的 `shutil.copy2(s, d)`。
- 守卫已在：`check_skill_copy_sync.py` 逐文件比内容，源面跑 rc=0 表示内容一致；但它**看不见 git 的 stat 缓存**，所以「内容一致 + git 判未改」这种状态它无法报。
- 准出前置已有 11 门（本批 `closeout-evidence-chain` 刚增到 11）；新增门排在其后。

## Goals / Non-Goals

**Goals:**
- 同步动作写入后，git 立刻把副本视为「已改动」（内容确实变了时必须可见）。
- 准出时「已同步」不只是一句声称，而是 `check_skill_copy_sync` 的真实结论。

**Non-Goals:**
- 不引入「强制 `git add -f`」这类绕过 stat 的手段（会掩盖而非暴露）。
- 不改副本目录结构、不改镜像目标集合。
- 不追溯历史提交中的 mtime 问题。

## Decisions

### D1 `shutil.copy2` → 「内容复制 + 时间戳置为写入时刻」

`shutil.copyfile(s, d)` 后 `os.utime(d, None)`（把 mtime 置为当前时刻）。

- 理由：git 的 stat 缓存以 mtime/size 判定；mtime 每写必变即保证可见。
- 替代否掉：保留 mtime + `git update-index --again`——依赖调用方记得跑第二条命令，正是当前缺陷的成因。
- 替代否掉：始终 `git add -f`——掩盖「内容是否真变」的事实。
- 代价：副本不再继承源 mtime（元数据一致性让位于可见性，符合本 change 目的）。

### D2 准出前置增「副本同步」门

`verify-standards.md` §三 增第 12 门：本轮改动触及 `skills/` → 末次内容提交后跑 `check_skill_copy_sync.py`（源面执行），红即停；未触及记「不适用」。

- 理由：把「准出声称已同步」变成机械结论；与第 7 门（本地镜像同步执行）互补——第 7 门管「做了」，第 12 门管「结果对」。
- 替代否掉：只在 skill 文本提醒——历史已证明会被跳过。

## Risks / Trade-offs

- [每次同步都让 git 看到全部副本变更] → 这正是目标；提交粒度仍在「一次同步一次提交」。
- [mtime 现时为每次写入变化，可能触发无关的 stat 刷新] → 内容不变时 `git add` 无 diff，不产生空提交。
- [D2 门在未改 skills 的轮次不适用] → 记「不适用」并留痕，不阻断。

## Migration Plan

1. 提交 D1（写入方式）+ 单测（同步后 mtime ≠ 源 mtime、git 可见）；
2. 提交 D2（准出前置第 12 门）；
3. 回归：`test_local_copy_sync.py` + `check_skill_copy_sync.py` 双向绿。

回滚：单点回滚即恢复 mtime 继承；不影响已提交副本内容。

## Open Questions

- 无。
