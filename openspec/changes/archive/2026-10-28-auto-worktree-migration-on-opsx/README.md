# auto-worktree-migration-on-opsx

openspec propose/apply/update 三命令执行前的 worktree 迁移检查规范：确保会话落在 change 自己的 worktree（已在则原地、存在不在则迁入、不存在则 propose 新建+迁入+建分支），apply/update 禁止新建
