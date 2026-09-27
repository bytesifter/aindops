// skill 注册清单（单一权威）：CLI 据此生成本地 command 入口
// 新 skill 加入时在此登记，and install/update 自动为其生成 command。
export interface SkillEntry {
  /** skill 目录名（= SKILL.md name = openspec spec ID） */
  id: string;
  /** command 描述，出现在 /and-<id> 命令目录 */
  description: string;
}

export const SKILLS: SkillEntry[] = [
  {
    id: "and-worktree-analyze",
    description: "worktree 分析（只读盘点当前应用 worktree/会话/分支并分类展示）",
  },
  {
    id: "and-worktree-cleanup",
    description: "worktree 清理（依赖 analyze，对超龄 feature 分支确认后级联清理）",
  },
  {
    id: "and-worktree-solidify",
    description: "worktree 固化（提交、落分支、合并 master、推送远端收尾链）",
  },
  // 后续 and-* skill（and-norm-audit / and-validate-article 等）随扩展在此登记
];
