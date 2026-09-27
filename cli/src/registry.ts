// skill 注册清单（单一权威）：CLI 据此生成本地 command 入口
// 新 skill 加入时在此登记，and init/update 自动为其生成 command。
export interface SkillEntry {
  /** skill 目录名（= SKILL.md name = openspec spec ID） */
  id: string;
  /** command 描述，出现在 /and-<id> 命令目录 */
  description: string;
}

export const SKILLS: SkillEntry[] = [
  {
    id: "and-design-system-audit",
    description: "设计文档体系审计（程序项目设计文档合理性校验，规范驱动只读报告）",
  },
  {
    id: "and-implementation-audit",
    description: "实现侧审计（对照真实代码与设计声明的自洽性，四态判定只读报告）",
  },
  {
    id: "and-norm-audit",
    description: "规范体系自审计（AGENTS-*.md 八维度只读体检）",
  },
  {
    id: "and-openspec-upstream-audit",
    description: "openspec change 上游引用审计（校验 change 不脱离上游、不越界）",
  },
  {
    id: "and-validate-article",
    description: "技术文章校验（多源独立评审，发布前自检）",
  },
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
];
