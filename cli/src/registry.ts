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
    id: "and-worktree-manage",
    description: "worktree 收尾管理（分析差异、合并主干、落分支、推送远端）",
  },
  // 后续 and-* skill（and-norm-audit / and-validate-article 等）随扩展在此登记
];
