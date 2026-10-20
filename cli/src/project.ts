// 项目状态判定：是否已安装 AndOps、是否为 linked worktree
import { promises as fs } from "node:fs";
import * as path from "node:path";
import { pathExists } from "./paths.js";

/**
 * 已安装判据（任一）：manifest / `.opencode/commands/and-*.md` / `.opencode/skills/and-*` 目录。
 * 只看直接子项；`_shared/`、`andops.yaml`、`AGENTS.md` 单独存在都不算安装。
 */
export async function isInstalledProject(targetDir: string): Promise<boolean> {
  const openDir = path.join(targetDir, ".opencode");
  if (await pathExists(path.join(openDir, ".andops-manifest.json"))) return true;

  try {
    const commands = await fs.readdir(path.join(openDir, "commands"), { withFileTypes: true });
    if (commands.some((entry) => entry.isFile() && /^and-.+\.md$/.test(entry.name))) return true;
  } catch {
    // commands 目录不存在
  }

  try {
    const skills = await fs.readdir(path.join(openDir, "skills"), { withFileTypes: true });
    if (skills.some((entry) => entry.isDirectory() && entry.name.startsWith("and-"))) return true;
  } catch {
    // skills 目录不存在
  }

  return false;
}

export interface WorktreeInfo {
  linked: boolean;
  warning?: string;
}

/**
 * AndOps 仓库判定：含 `cli/templates/AGENTS.md.template`。
 * 仅做存在性判定，供登记表迁移筛选源时复用。
 */
export async function isValidRepoRoot(repoRoot: string): Promise<boolean> {
  return pathExists(path.join(repoRoot, "cli", "templates", "AGENTS.md.template"));
}

/** 校验并抛错；报错文案被 CLI 与测试依赖 */
export async function validateRepoRoot(repoRoot: string): Promise<void> {
  const marker = path.join(repoRoot, "cli", "templates", "AGENTS.md.template");
  if (!(await pathExists(marker))) {
    throw new Error(`不是有效的 AndOps 仓库（缺 ${marker}）：${repoRoot}`);
  }
}

/**
 * linked worktree 检测（纯 fs，不调用 git）：
 * `.git` 为文件 → 读 `gitdir:` → 该 gitdir 下存在 `commondir` 即 linked worktree。
 * submodule 通常无 `commondir`，不跳过；检测失败按非 worktree 处理并警告。
 */
export async function detectLinkedWorktree(targetDir: string): Promise<WorktreeInfo> {
  const dotGit = path.join(targetDir, ".git");
  let stat;
  try {
    stat = await fs.stat(dotGit);
  } catch {
    return { linked: false };
  }
  if (!stat.isFile()) return { linked: false };

  let text: string;
  try {
    text = await fs.readFile(dotGit, "utf8");
  } catch (err) {
    return { linked: false, warning: `无法读取 ${dotGit}：${(err as Error).message}` };
  }
  const match = text.match(/^gitdir:\s*(.+)$/m);
  if (!match) return { linked: false, warning: `无法解析 ${dotGit} 的 gitdir` };

  const raw = match[1].trim();
  const gitdir = path.isAbsolute(raw) ? raw : path.resolve(targetDir, raw);
  if (await pathExists(path.join(gitdir, "commondir"))) return { linked: true };
  return { linked: false };
}
