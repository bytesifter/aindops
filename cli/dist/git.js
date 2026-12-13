// git 机械面：源/目标脏检查（只读）+ update 固化档 commit/push。
// 固化 commit 仅经 aind update 固化档触发（主干检出 + 默认开启，--no-solidify 关闭）；
// push 仅经显式 --push 且 post-commit 成功后执行；--no-solidify 下本模块回到纯只读。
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
/**
 * 目标项目脏检查：检查面路径集由调用方传入（AGENTS.md + 现存宿主装配面，design D5），
 * 不再硬编码两面——dsh-only 项目（.dsh 装配面）由此纳入检查。
 */
export function checkTargetDirty(targetDir, paths) {
    return gitDirty(targetDir, paths);
}
/** 主干名闭集（design D3 裁量：master / main；复议改此一行常量） */
export const MAIN_BRANCHES = ["master", "main"];
/** 主干检出判定（design D3）：`git branch --show-current`，空输出 = detached HEAD */
export async function branchCurrent(dir) {
    try {
        const { stdout } = await execFileAsync("git", ["-C", dir, "branch", "--show-current"], { timeout: 5000, windowsHide: true, maxBuffer: 1024 * 1024 });
        const name = stdout.trim();
        return { branch: name.length > 0 ? name : null, unavailable: false };
    }
    catch (err) {
        return {
            branch: null,
            unavailable: true,
            warning: `无法判定目标项目检出分支（${dir}）：${err.message}`,
        };
    }
}
/** HEAD 短 SHA；取不到（非 git 工作树 / 命令失败）返回 null，由调用方以 unknown 占位并记警告 */
export async function headShortSha(dir) {
    try {
        const { stdout } = await execFileAsync("git", ["-C", dir, "rev-parse", "--short", "HEAD"], { timeout: 5000, windowsHide: true, maxBuffer: 1024 * 1024 });
        const sha = stdout.trim();
        return sha.length > 0 ? sha : null;
    }
    catch {
        return null;
    }
}
/**
 * 固化提交（design D2）：`git add -A` + `git commit -m`——staged + unstaged + untracked 全部入提交，
 * `.gitignore` 忽略件由 git 天然排除；带超时与 maxBuffer，风格同 gitDirty。
 */
export async function solidifyCommit(dir, message) {
    const opts = { timeout: 15000, windowsHide: true, maxBuffer: 4 * 1024 * 1024 };
    try {
        await execFileAsync("git", ["-C", dir, "add", "-A"], opts);
    }
    catch (err) {
        return { ok: false, commitSha: null, message: err.message };
    }
    try {
        await execFileAsync("git", ["-C", dir, "commit", "-m", message], opts);
    }
    catch (err) {
        const e = err;
        const text = `${e.stderr ?? ""}\n${e.stdout ?? ""}\n${e.message ?? ""}`.trim();
        if (/nothing to commit/.test(text))
            return { ok: true, commitSha: null, nothing: true };
        return { ok: false, commitSha: null, message: text };
    }
    const sha = await headShortSha(dir);
    if (!sha) {
        return { ok: false, commitSha: null, message: "commit 已执行但取新提交短 SHA 失败" };
    }
    return { ok: true, commitSha: sha };
}
/** 推当前分支至其 upstream（design D4：无 upstream 返回可警告的失败态，不推；失败不重试） */
export async function pushCurrent(dir) {
    let upstream = "";
    try {
        const res = await execFileAsync("git", ["-C", dir, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"], { timeout: 5000, windowsHide: true, maxBuffer: 1024 * 1024 });
        upstream = res.stdout.trim();
    }
    catch {
        return { ok: false, noUpstream: true, message: "当前分支无 upstream，未推送" };
    }
    if (upstream.length === 0) {
        return { ok: false, noUpstream: true, message: "当前分支无 upstream，未推送" };
    }
    // 显式推 HEAD 到 upstream 分支，不依赖 push.default 配置
    const slash = upstream.indexOf("/");
    const pushArgs = slash > 0
        ? ["-C", dir, "push", upstream.slice(0, slash), `HEAD:${upstream.slice(slash + 1)}`]
        : ["-C", dir, "push"];
    try {
        await execFileAsync("git", pushArgs, { timeout: 60000, windowsHide: true, maxBuffer: 4 * 1024 * 1024 });
        return { ok: true };
    }
    catch (err) {
        const e = err;
        return { ok: false, message: (e.stderr ?? e.message ?? "git push 失败").trim() };
    }
}
