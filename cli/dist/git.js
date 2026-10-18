// git 只读检查：源仓库 skills/ 脏状态、目标项目脏状态（永不 commit/push）
import { execFile } from "node:child_process";
import { promisify } from "node:util";
const execFileAsync = promisify(execFile);
/** `git -C <dir> status --porcelain -- <paths>`；只读、带超时 */
export async function gitDirty(dir, paths) {
    try {
        const { stdout } = await execFileAsync("git", ["-C", dir, "status", "--porcelain", "--", ...paths], { timeout: 5000, windowsHide: true, maxBuffer: 1024 * 1024 });
        const output = stdout.trim();
        return { dirty: output.length > 0, unavailable: false, output };
    }
    catch (err) {
        const message = err.message;
        return {
            dirty: false,
            unavailable: true,
            warning: `无法检测 git 脏状态（${dir}）：${message}`,
        };
    }
}
/** 源仓库：仅检查 skills/ 未提交改动 */
export function checkSourceDirty(repoRoot) {
    return gitDirty(repoRoot, ["skills"]);
}
/** 目标项目：best-effort 检查受管面；只警告，不阻止 */
export function checkTargetDirty(targetDir) {
    return gitDirty(targetDir, [".opencode", "AGENTS.md"]);
}
