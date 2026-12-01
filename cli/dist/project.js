// 项目状态判定：是否已安装 AINDops、是否为 linked worktree
import { promises as fs } from "node:fs";
import * as path from "node:path";
import { pathExists } from "./paths.js";
import { HOST_PROFILES, SUPPORTED_TARGETS } from "./hosts.js";
/**
 * 已安装判据（任一宿主面板）：manifest / `commands/aind-*.md`（旧 aind-*.md 兼容）/ `skills/aind-*`（旧 aind-* 兼容）。
 * 只看直接子项；`_shared/`、`aindops.yaml`、`AGENTS.md` 单独存在都不算安装。
 * 逐宿主探测 `.opencode/` 与 `.dsh/`（后者无命令面，故只查 manifest 与 skills）。
 */
export async function isInstalledProject(targetDir) {
    for (const id of SUPPORTED_TARGETS) {
        const profile = HOST_PROFILES[id];
        const hostDir = path.join(targetDir, profile.hostDir);
        if (await pathExists(path.join(hostDir, profile.manifestFile)))
            return true;
        if (await pathExists(path.join(hostDir, ".andops-manifest.json")))
            return true;
        if (profile.commandsSubdir !== null) {
            try {
                const commands = await fs.readdir(path.join(hostDir, profile.commandsSubdir), {
                    withFileTypes: true,
                });
                if (commands.some((entry) => entry.isFile() && /^(aind|and)-.+\.md$/.test(entry.name)))
                    return true;
            }
            catch {
                // commands 目录不存在
            }
        }
        try {
            const skills = await fs.readdir(path.join(hostDir, profile.skillsSubdir), {
                withFileTypes: true,
            });
            if (skills.some((entry) => entry.isDirectory() && /^(aind|and)-/.test(entry.name)))
                return true;
        }
        catch {
            // skills 目录不存在
        }
    }
    return false;
}
/**
 * AINDops 仓库判定：含 `cli/templates/AGENTS.md.template`。
 * 仅做存在性判定，供登记表迁移筛选源时复用。
 */
export async function isValidRepoRoot(repoRoot) {
    return pathExists(path.join(repoRoot, "cli", "templates", "AGENTS.md.template"));
}
/** 校验并抛错；报错文案被 CLI 与测试依赖 */
export async function validateRepoRoot(repoRoot) {
    const marker = path.join(repoRoot, "cli", "templates", "AGENTS.md.template");
    if (!(await pathExists(marker))) {
        throw new Error(`不是有效的 AINDops 仓库（缺 ${marker}）：${repoRoot}`);
    }
}
/**
 * linked worktree 检测（纯 fs，不调用 git）：
 * `.git` 为文件 → 读 `gitdir:` → 该 gitdir 下存在 `commondir` 即 linked worktree。
 * submodule 通常无 `commondir`，不跳过；检测失败按非 worktree 处理并警告。
 */
export async function detectLinkedWorktree(targetDir) {
    const dotGit = path.join(targetDir, ".git");
    let stat;
    try {
        stat = await fs.stat(dotGit);
    }
    catch {
        return { linked: false };
    }
    if (!stat.isFile())
        return { linked: false };
    let text;
    try {
        text = await fs.readFile(dotGit, "utf8");
    }
    catch (err) {
        return { linked: false, warning: `无法读取 ${dotGit}：${err.message}` };
    }
    const match = text.match(/^gitdir:\s*(.+)$/m);
    if (!match)
        return { linked: false, warning: `无法解析 ${dotGit} 的 gitdir` };
    const raw = match[1].trim();
    const gitdir = path.isAbsolute(raw) ? raw : path.resolve(targetDir, raw);
    if (await pathExists(path.join(gitdir, "commondir")))
        return { linked: true };
    return { linked: false };
}
