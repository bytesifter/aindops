// 命令编排：init / update / update --all / list / forget
import * as path from "node:path";
import { promises as fs } from "node:fs";
import { isInstalledProject, detectLinkedWorktree, validateRepoRoot, } from "./project.js";
import { branchCurrent, checkSourceDirty, checkTargetDirty, headShortSha, MAIN_BRANCHES, pushCurrent, solidifyCommit, } from "./git.js";
import { normalizePath, inspectPath, pathKey, samePath } from "./paths.js";
import { SUPPORTED_TARGETS, HOST_PROFILES } from "./hosts.js";
import { CLI_VERSION } from "./version.js";
import { applyUpdate, assertTarget, buildUpdatePlan, confirm, deployInit, manifestTargetsOf, planStatus, pruneManifestTargets, readManifest, } from "./opencode.js";
import * as installs from "./installs.js";
class Reporter {
    json;
    command;
    constructor(json, command) {
        this.json = json;
        this.command = command;
    }
    info(message) {
        const stream = this.json ? process.stderr : process.stdout;
        stream.write(message.endsWith("\n") ? message : `${message}\n`);
    }
    warn(message) {
        process.stderr.write(`! ${message}\n`);
    }
    error(message) {
        process.stderr.write(`✗ ${message}\n`);
    }
    jsonOut(value) {
        process.stdout.write(JSON.stringify(value, null, 2) + "\n");
    }
    fatal(message) {
        if (this.json)
            this.jsonOut({ command: this.command, ok: false, error: { message } });
        this.error(message);
    }
}
function nowIso() {
    return new Date().toISOString();
}
function dedupeWarnings(warnings) {
    return [...new Set(warnings)];
}
function zeroSummary() {
    return {
        total: 0,
        updated: 0,
        unchanged: 0,
        partial: 0,
        blocked: 0,
        pruned: 0,
        unreachable: 0,
        missing: 0,
        notInstalled: 0,
        skipped: 0,
        failed: 0,
    };
}
function summarize(items) {
    const summary = zeroSummary();
    summary.total = items.length;
    for (const item of items) {
        switch (item.status) {
            case "updated":
                summary.updated++;
                break;
            case "unchanged":
                summary.unchanged++;
                break;
            case "partial":
                summary.partial++;
                break;
            case "blocked":
                summary.blocked++;
                break;
            case "pruned":
                summary.pruned++;
                break;
            case "unreachable":
                summary.unreachable++;
                break;
            case "missing":
                summary.missing++;
                break;
            case "not-installed":
                summary.notInstalled++;
                break;
            case "skipped":
                summary.skipped++;
                break;
            case "failed":
                summary.failed++;
                break;
        }
    }
    return summary;
}
function actionsOfPlan(plan) {
    const actions = [{ face: "agents", action: plan.agents.action }];
    const commandCount = plan.commands.filter((command) => command.changed).length;
    if (commandCount > 0)
        actions.push({ face: "commands", action: "write", count: commandCount });
    const skillCount = plan.skills.reduce((sum, skill) => sum + skill.files.filter((file) => file.changed).length, 0);
    if (skillCount > 0)
        actions.push({ face: "skills", action: "write", count: skillCount });
    if (plan.stale.length > 0)
        actions.push({ face: "prune", action: "remove", count: plan.stale.length });
    actions.push({ face: "declaration", action: plan.declaration.action });
    actions.push({ face: "machines", action: plan.machines.action });
    actions.push({ face: "manifest", action: plan.manifest.changed ? "write" : "noop" });
    const migrationCount = plan.normMigration.items.filter((item) => item.action === "move" || item.action === "delete").length;
    if (migrationCount > 0) {
        actions.push({ face: "normMigration", action: "write", count: migrationCount });
    }
    return actions;
}
function agentsLabel(action) {
    switch (action) {
        case "create":
            return "创建";
        case "refresh":
            return "刷新";
        case "noop":
            return "无变更";
        case "blocked":
            return "阻止（未覆盖）";
        case "skip":
            return "源仓库跳过";
        default:
            return action;
    }
}
function formatPlanLines(plan) {
    const lines = [];
    lines.push(`AGENTS.md：${agentsLabel(plan.agents.action)}（${plan.agents.reason}）`);
    const commandCount = plan.commands.filter((command) => command.changed).length;
    lines.push(`command：${commandCount > 0 ? `${commandCount} 项变更` : "无变更"}`);
    const skillCount = plan.skills.reduce((sum, skill) => sum + skill.files.filter((file) => file.changed).length, 0);
    lines.push(`skills：${skillCount > 0 ? `${skillCount} 个文件变更` : "无变更"}`);
    lines.push(`清理：${plan.stale.length > 0 ? `${plan.stale.length} 项` : "无"}`);
    const declaration = plan.declaration.action === "create"
        ? "生成"
        : plan.declaration.action === "backfill"
            ? `补齐 ${plan.declaration.keys.join("、")}`
            : plan.declaration.action === "validate"
                ? "校验通过"
                : "跳过";
    lines.push(`声明面：${declaration}`);
    const machines = plan.machines.action === "create"
        ? "创建"
        : plan.machines.action === "gitkeep"
            ? "补 .gitkeep 占位"
            : "无变更";
    lines.push(`机器配置面：${machines}`);
    lines.push(`部署清单：${plan.manifest.changed ? "更新" : "无变更"}`);
    const moves = plan.normMigration.items.filter((item) => item.action === "move").length;
    const deletes = plan.normMigration.items.filter((item) => item.action === "delete").length;
    lines.push(`规范副本：${moves + deletes > 0 ? `${moves} 项迁入项目层 / ${deletes} 项删除` : "无变更"}`);
    for (const warning of plan.warnings)
        lines.push(`警告：${warning}`);
    for (const blocker of plan.blockers)
        lines.push(`阻止：${blocker}`);
    return lines;
}
async function assertTargetDir(targetDir) {
    let stat;
    try {
        stat = await fs.stat(targetDir);
    }
    catch {
        throw new Error(`目标目录不存在或不可访问：${targetDir}`);
    }
    if (!stat.isDirectory())
        throw new Error(`目标不是目录：${targetDir}`);
}
const LINKED_WORKTREE_SKIP_REASON = "linked worktree 不是部署目标（其 .opencode 由 git 提供）；已跳过并将移出登记表";
/**
 * 目标侧准入（design D1/D2）：linked worktree 的 `.opencode/` 由 git 检出提供，
 * 外部部署会与分支状态竞争，故单项目模式直接拒绝、不产生任何写入。
 * 检测失败沿用既有行为：按非 worktree 处理并保留 warning（design D5）。
 */
async function rejectLinkedWorktreeTarget(targetDir, reporter) {
    const worktree = await detectLinkedWorktree(targetDir);
    if (worktree.warning)
        reporter.warn(worktree.warning);
    if (worktree.linked) {
        throw new Error(`linked worktree 不是安装目标，请在主工作树执行：${targetDir}`);
    }
}
/** 读源仓库环境变量：AINDOPS_REPO 优先；旧名 ANDOPS_REPO 兼容读一版（告警一次） */
let legacyRepoEnvWarned = false;
function readRepoEnv() {
    const nu = process.env.AINDOPS_REPO;
    if (nu && nu.trim().length > 0)
        return nu;
    const legacy = process.env.ANDOPS_REPO;
    if (legacy && legacy.trim().length > 0) {
        if (!legacyRepoEnvWarned) {
            legacyRepoEnvWarned = true;
            process.stderr.write("[aindops] 环境变量 ANDOPS_REPO 已更名 AINDOPS_REPO（本版兼容读取；请改用新名）\n");
        }
        return legacy;
    }
    return null;
}
function resolveInitSource(args) {
    if (args.repo)
        return normalizePath(args.repo);
    const envRepo = readRepoEnv();
    if (envRepo && envRepo.trim().length > 0)
        return normalizePath(envRepo.trim());
    throw new Error("缺少 AINDops 仓库路径：请传 --repo <path> 或设置环境变量 AINDOPS_REPO");
}
function resolveUpdateSource(args, registry) {
    return (async () => {
        if (args.repo)
            return { repoRoot: await normalizePath(args.repo), pinnedBy: "flag" };
        const envRepo = readRepoEnv();
        if (envRepo && envRepo.trim().length > 0) {
            return { repoRoot: await normalizePath(envRepo.trim()), pinnedBy: "env" };
        }
        const globalSource = registry.source.repoRoot;
        if (globalSource)
            return { repoRoot: globalSource, pinnedBy: "registry" };
        throw new Error("缺少 AINDops 仓库路径：请传 --repo <path>、设置环境变量 AINDOPS_REPO，或先建立全局源（aind init --repo <path>）");
    })();
}
/**
 * 全局源写入决策（见 design D12）：
 * - init：仅空源时 seed；非空不改，源不同时警告
 * - update：显式 --repo 为 pin；AINDOPS_REPO 仅空源时 seed；取自登记表则 none
 * - 任何写入前：源为 linked worktree 则拒绝写入（init 需要 seed 时直接报错）
 */
async function planSourceWrite(options) {
    const { command, sourceRepoRoot, pinnedBy, currentSource } = options;
    const worktree = await detectLinkedWorktree(sourceRepoRoot);
    const linked = worktree.linked;
    if (command === "init") {
        if (currentSource === null) {
            if (linked) {
                return {
                    intent: { mode: "none" },
                    warning: null,
                    error: `源是 linked worktree，不能作为全局源：${sourceRepoRoot}（请改用稳定 checkout，或加 --no-register 只安装不登记）`,
                };
            }
            return { intent: { mode: "seed", repoRoot: sourceRepoRoot }, warning: null, error: null };
        }
        if (samePath(sourceRepoRoot, currentSource)) {
            return { intent: { mode: "none" }, warning: null, error: null };
        }
        return {
            intent: { mode: "none" },
            warning: `本次安装源自 ${sourceRepoRoot}，但本机登记源为 ${currentSource}；后续 aind update 将使用后者。` +
                `如需切换全局源，请在已登记项目内执行：aind update --repo ${sourceRepoRoot}`,
            error: null,
        };
    }
    if (pinnedBy === "registry")
        return { intent: { mode: "none" }, warning: null, error: null };
    if (pinnedBy === "env" && currentSource !== null) {
        return { intent: { mode: "none" }, warning: null, error: null };
    }
    if (linked) {
        return {
            intent: { mode: "none" },
            warning: `源是 linked worktree，已跳过写入全局源：${sourceRepoRoot}`,
            error: null,
        };
    }
    return {
        intent: pinnedBy === "flag" ? { mode: "pin", repoRoot: sourceRepoRoot } : { mode: "seed", repoRoot: sourceRepoRoot },
        warning: null,
        error: null,
    };
}
// ---- init 的宿主选择（design D7/D8）----
const HOST_DIRS_INIT = Object.values(HOST_PROFILES).map((p) => p.hostDir); // 清单单一权威：norms/agents-defaults.yaml `hosts` 段
/** --no-solidify 回退现状文案（design D8 末行） */
const SOLIDIFY_OFF_WARNING = "目标项目有未提交改动；CLI 不会执行 git commit / push";
/** 主干检出预告文案（design D1/D2：预检警告改「将固化」，明示组合语义） */
const SOLIDIFY_PREVIEW_WARNING = "目标项目有未提交改动；固化为默认开启，将提交检出上全部未提交内容（含在途改动）为 chore(aindops) 提交";
/** 非主干检出警告（design D3：手工提交指引） */
const SOLIDIFY_NON_MAIN_WARNING = "目标项目有未提交改动；非主干检出跳过固化，请先手工提交未提交内容，或使用 --no-solidify 后自行处理";
/** 非 main 检出、apply 有写入时的产物提示 */
const SOLIDIFY_NON_MAIN_APPLY_WARNING = "非主干检出跳过固化，升级产物未提交，请手工提交";
/** pre-commit 失败的手工指引（design D8） */
const SOLIDIFY_PRE_COMMIT_HINT = "请手工提交未提交内容，或使用 --no-solidify 跳过固化后重试";
/** post-commit 失败警告前缀（design D8：apply 已完成，不回滚） */
const SOLIDIFY_POST_COMMIT_FAIL_PREFIX = "固化 post-commit 失败（升级产物未提交，请手工提交）";
function decisionToOutcome(decision, args) {
    return {
        mode: decision.mode,
        preMessage: decision.preMessage,
        postMessage: decision.postMessage,
        preCommitSha: null,
        postCommitSha: null,
        push: args.push && decision.mode === "on"
            ? "requested"
            : args.push && decision.mode === "non-main"
                ? "skipped-non-main"
                : "not-requested",
        pushMessage: null,
    };
} /**
 * 固化决策与预检警告（design D1-D4/D8）：
 * - off（--no-solidify）：回退现状仅警告；
 * - unavailable（非 git 工作树 / git 不可用）：降级警告继续 apply（脏检查层已报时不再重复分支警告）；
 * - non-main（detached HEAD 或非主干名）：跳过两段固化，警告手工指引；
 * - on（主干检出）：预告组合语义；有现场时产出 pre 提交信息（源短 SHA 取不到以 unknown 占位并记警告）。
 */
async function planSolidify(targetDir, sourceRepoRoot, args, dirty, dirtyUnavailable, warnings) {
    if (!args.solidify) {
        if (args.push)
            warnings.push("--no-solidify 下 --push 不生效（无固化提交可推）");
        if (dirty)
            warnings.push(SOLIDIFY_OFF_WARNING);
        return { mode: "off", dirty, preMessage: null, postMessage: null };
    }
    const branch = await branchCurrent(targetDir);
    if (branch.unavailable) {
        if (args.push)
            warnings.push("git 不可用，--push 未执行");
        if (!dirtyUnavailable && branch.warning)
            warnings.push(branch.warning);
        return { mode: "unavailable", dirty, preMessage: null, postMessage: null };
    }
    const isMain = branch.branch !== null && MAIN_BRANCHES.includes(branch.branch);
    if (!isMain) {
        if (dirty)
            warnings.push(SOLIDIFY_NON_MAIN_WARNING);
        if (args.push)
            warnings.push("--push 在非主干检出不生效（固化闸门），请手工推送");
        return { mode: "non-main", dirty, preMessage: null, postMessage: null };
    }
    let preMessage = null;
    if (dirty) {
        warnings.push(SOLIDIFY_PREVIEW_WARNING);
        const sha = sourceRepoRoot ? await headShortSha(sourceRepoRoot) : null;
        if (!sha)
            warnings.push("无法取源仓库 HEAD 短 SHA，pre-update 提交信息以 unknown 占位");
        preMessage = `chore(aindops): pre-update ${sha ?? "unknown"}`;
    }
    return { mode: "on", dirty, preMessage, postMessage: `chore(aindops): update ${CLI_VERSION}` };
}
/** 执行固化 pre-commit（design D1：确认后、apply 前）；失败返回错误文案（blocked，D8） */
async function runPreCommit(targetDir, decision) {
    if (!decision || decision.mode !== "on" || !decision.preMessage)
        return { sha: null, error: null };
    const pre = await solidifyCommit(targetDir, decision.preMessage);
    if (!pre.ok) {
        return {
            sha: null,
            error: `固化 pre-commit 失败，未执行 apply：${pre.message}（${SOLIDIFY_PRE_COMMIT_HINT}）`,
        };
    }
    return { sha: pre.commitSha, error: null };
}
/** 执行固化 post-commit 与可选 push（design D1/D4）；失败返回追加警告 */
async function runPostCommitAndPush(targetDir, decision, outcome, appliedStatus, warnings) {
    if (!decision || decision.mode !== "on")
        return;
    if (appliedStatus !== "updated" && appliedStatus !== "partial")
        return;
    if (!decision.postMessage)
        return;
    const post = await solidifyCommit(targetDir, decision.postMessage);
    if (post.ok && post.commitSha) {
        outcome.postCommitSha = post.commitSha;
    }
    else if (!post.ok) {
        warnings.push(`${SOLIDIFY_POST_COMMIT_FAIL_PREFIX}：${post.message}`);
    }
    // push（design D4）：仅主干检出且 post-commit 成功后执行；失败记警告，不改 status，不重试不回滚
    if (outcome.push === "requested" && outcome.postCommitSha) {
        const push = await pushCurrent(targetDir);
        if (push.ok) {
            outcome.push = "pushed";
        }
        else {
            outcome.push = push.noUpstream ? "no-upstream" : "push-failed";
            outcome.pushMessage = push.message ?? null;
            warnings.push(`固化提交未推送（提交保留，可人工重放）：${push.message}`);
        }
    }
}
const HOST_DIR_TO_TARGET = { ".opencode": "opencode", ".dsh": "dsh" };
async function fileExists(p) {
    try {
        await fs.access(p);
        return true;
    }
    catch {
        return false;
    }
}
/** 目标目录中已存在的宿主声明面（.opencode / .dsh 中含 aindops.yaml 者） */
async function declaredHostFaces(targetDir) {
    const hits = [];
    for (const host of HOST_DIRS_INIT) {
        if (await fileExists(path.join(targetDir, host, "aindops.yaml")) || await fileExists(path.join(targetDir, host, "andops.yaml")))
            hits.push(host);
    }
    return hits;
}
/**
 * 解析 init 的目标宿主（design D7/D8，判据完全确定、不探测本机状态）：
 * 显式 --target 优先；否则沿用目标目录已有声明面；都无事实 -> 报错要求显式。
 * 换宿主（显式 target 与已有面不同）-> fail-closed 并给两条指引。
 */
async function resolveInitTarget(targetDir, args) {
    const faces = await declaredHostFaces(targetDir);
    if (faces.length > 1) {
        throw new Error(`声明面分裂：${faces.map((h) => h + "/aindops.yaml").join(" 与 ")} 并存——` +
            "当前项目已进入不可用态，请先删除多余的一份再 init");
    }
    const installedTarget = faces[0] ? HOST_DIR_TO_TARGET[faces[0]] : null;
    if (args.targetExplicit) {
        if (installedTarget && installedTarget !== args.target) {
            throw new Error(`换宿主被拒绝：检测到 ${faces[0]}/aindops.yaml（${installedTarget}），本轮 target=${args.target}；` +
                "请先删除旧面后重装，或等待 aind switch 能力（[禁止] 产出双声明面）");
        }
        return args.target;
    }
    if (installedTarget) {
        throw new Error(`目标已安装 ${installedTarget} 面：请用 aind update 更新；若要换宿主，先删除 ${faces[0]}/ 后重装`);
    }
    throw new Error(`未指定宿主：目标目录无 aindops.yaml 声明面，且未显式传 --target（可选：${SUPPORTED_TARGETS.join(" | ")}）`);
}
// ---- update 宿主目标集（design D1/D2/D3；与 init 的不变量对称） ----
/** 拆分文案与 init 同一口径（唯一出处：本常量） */
function splitFacesError(faces) {
    return new Error(`声明面分裂：${faces.map((h) => h + "/aindops.yaml").join(" 与 ")} 并存——` +
        "当前项目已进入不可用态，请先删除多余的一份再 update");
}
/**
 * update 的生效目标集：只更新**已存在的声明面**。
 * - 双面态：fail-closed（与 init 同文案）
 * - 显式 --target 但该面无声明：fail-closed（[禁止] 安装新宿主；安装只走 init）
 * - 缺省：manifest.targets ∩ faces；已卸宿主只记 warning，不重建（设计 D1）
 */
async function effectiveUpdateTargets(targetDir, args) {
    const faces = await declaredHostFaces(targetDir);
    if (faces.length > 1)
        throw splitFacesError(faces);
    const installed = faces.map((h) => HOST_DIR_TO_TARGET[h]);
    if (args.targetExplicit) {
        if (!installed.includes(args.target)) {
            throw new Error(`目标未安装 ${args.target} 面：update [禁止] 安装新宿主。` +
                `如需安装：先移除现有 ${faces[0] ?? "（无）"}/ 声明面，再 aind init --target ${args.target}`);
        }
        return { targets: [args.target], warnings: [] };
    }
    const declared = manifestTargetsOf((await readManifest(targetDir)).manifest);
    const targets = declared.filter((t) => installed.includes(t));
    const warnings = declared
        .filter((t) => !installed.includes(t))
        .map((t) => `已卸载宿主 ${t}：manifest 仍记，跳过（aind update --prune-targets 可收敛）`);
    if (targets.length === 0) {
        throw new Error(`无可更新的宿主面：manifest targets=[${declared.join(", ")}]，现存声明面=[${installed.join(", ")}]`);
    }
    return { targets, warnings };
}
/** --prune-targets：manifest.targets 收敛为现存声明面（幂等；无面拒绝） */
async function pruneUpdateTargets(targetDir) {
    const faces = await declaredHostFaces(targetDir);
    if (faces.length > 1)
        throw splitFacesError(faces);
    const keep = faces.map((h) => HOST_DIR_TO_TARGET[h]);
    return pruneManifestTargets(targetDir, keep);
}
// ---- init ----
export async function runInit(args) {
    const reporter = new Reporter(false, "init");
    try {
        const targetDir = path.resolve(process.cwd());
        await rejectLinkedWorktreeTarget(targetDir, reporter);
        const target = await resolveInitTarget(targetDir, args);
        assertTarget(target);
        const repoRoot = await resolveInitSource(args);
        await validateRepoRoot(repoRoot);
        await assertTargetDir(targetDir);
        if (await isInstalledProject(targetDir)) {
            reporter.warn("目标已安装 AINDops，建议使用 aind update；继续首次安装流程");
        }
        let registry = null;
        if (!args.noRegister) {
            // 可写预检在读登记之前：HOME 不可用（含路径含文件组件 ENOTDIR）时先报「不可写」，避免倒挂成误导性读失败诊断
            await installs.preflightRegistry();
            const read = await installs.readRegistry();
            for (const warning of read.warnings)
                reporter.warn(warning);
            registry = read.registry;
        }
        // 源写入决策在部署之前：需要 seed 而源是 worktree 时直接中止，不产生半状态
        let sourceIntent = { mode: "none" };
        if (registry) {
            const decision = await planSourceWrite({
                command: "init",
                sourceRepoRoot: repoRoot,
                pinnedBy: args.repo ? "flag" : "env",
                currentSource: registry.source.repoRoot,
            });
            if (decision.error)
                throw new Error(decision.error);
            if (decision.warning)
                reporter.warn(decision.warning);
            sourceIntent = decision.intent;
        }
        const dirty = await checkSourceDirty(repoRoot);
        if (dirty.dirty) {
            reporter.warn("源仓库 skills/ 有未提交改动（init 仅警告，继续部署）");
        }
        else if (dirty.unavailable && dirty.warning) {
            reporter.warn(dirty.warning);
        }
        if (args.forceNorms) {
            reporter.warn("--force-norms 已退役：团队层改走单源指针，本次忽略");
        }
        const result = await deployInit({
            repoRoot,
            targetDir,
            yes: args.yes,
            target,
        });
        for (const line of result.results)
            reporter.info(`  ✓ ${line}`);
        if (!args.noRegister && (await isInstalledProject(targetDir))) {
            try {
                await installs.upsert({
                    path: targetDir,
                    at: nowIso(),
                    cliVersion: CLI_VERSION,
                    source: sourceIntent,
                });
            }
            catch (err) {
                reporter.error(`安装登记失败：${err.message}`);
                return 1;
            }
        }
        return 0;
    }
    catch (err) {
        reporter.fatal(err.message);
        return 1;
    }
}
// ---- update（单项目） ----
async function runUpdateOne(args) {
    const reporter = new Reporter(args.json, "update");
    try {
        if (args.targetExplicit)
            assertTarget(args.target);
        const targetDir = await normalizePath(process.cwd());
        await rejectLinkedWorktreeTarget(targetDir, reporter);
        if (args.json && !args.dryRun && !args.yes) {
            throw new Error("--json 且非 --dry-run 时必须同时传 --yes（避免交互提示与 JSON 混流）");
        }
        if (!(await isInstalledProject(targetDir))) {
            throw new Error(`目标项目未安装 AINDops：${targetDir}（请先执行 aind init）`);
        }
        const warnings = [];
        let registry = {
            version: installs.REGISTRY_VERSION,
            source: { repoRoot: null },
            installs: [],
        };
        let record = null;
        if (args.noRegister) {
            try {
                const read = await installs.readRegistry();
                warnings.push(...read.warnings);
                registry = read.registry;
                record = await installs.findInstall(registry, targetDir);
            }
            catch {
                warnings.push("安装登记表损坏，--no-register 按未登记处理");
            }
        }
        else {
            // 可写预检在读登记之前（同 init/update --all：先探 HOME 可用性，防倒挂成读失败诊断）
            if (!args.dryRun)
                await installs.preflightRegistry();
            const read = await installs.readRegistry();
            warnings.push(...read.warnings);
            registry = read.registry;
            record = await installs.findInstall(registry, targetDir);
        }
        const source = await resolveUpdateSource(args, registry);
        await validateRepoRoot(source.repoRoot);
        let sourceIntent = { mode: "none" };
        if (!args.noRegister) {
            const decision = await planSourceWrite({
                command: "update",
                sourceRepoRoot: source.repoRoot,
                pinnedBy: source.pinnedBy,
                currentSource: registry.source.repoRoot,
            });
            if (decision.warning)
                warnings.push(decision.warning);
            sourceIntent = decision.intent;
        }
        const blockers = [];
        if (!samePath(source.repoRoot, targetDir)) {
            const dirty = await checkSourceDirty(source.repoRoot);
            if (dirty.dirty && !args.allowDirtySource) {
                blockers.push("源仓库 skills/ 有未提交改动，已阻止 apply（可加 --allow-dirty-source 放行）");
            }
            else if (dirty.unavailable && dirty.warning) {
                warnings.push(dirty.warning);
            }
        }
        // 检查面扩齐（design D5）：AGENTS.md + 现存宿主装配面（machines/ 与部署清单在宿主目录内随之覆盖）
        const targetDirty = await checkTargetDirty(targetDir, [
            "AGENTS.md",
            ...(await declaredHostFaces(targetDir)),
        ]);
        if (targetDirty.unavailable && targetDirty.warning)
            warnings.push(targetDirty.warning);
        // 固化决策（design D1-D4/D8）：档位 + 预检预告文案（进计划展示）
        const solidify = await planSolidify(targetDir, source.repoRoot, args, targetDirty.dirty, targetDirty.unavailable, warnings);
        if (args.pruneTargets) {
            const faces = await declaredHostFaces(targetDir);
            if (faces.length > 1)
                throw splitFacesError(faces);
            const keep = faces.map((h) => HOST_DIR_TO_TARGET[h]);
            if (args.dryRun) {
                reporter.info(`AINDops update --prune-targets（dry-run）：targets 将收敛为 [${keep.join(", ")}]`);
                return 0;
            }
            const pruned = await pruneUpdateTargets(targetDir);
            reporter.info(`AINDops update --prune-targets：${targetDir}`);
            reporter.info(`  targets -> [${pruned.targets.join(", ")}]${pruned.changed ? "" : "（无变化，幂等）"}`);
            if (args.json) {
                reporter.jsonOut({
                    command: "update",
                    pruned: true,
                    changed: pruned.changed,
                    targets: pruned.targets,
                    targetPath: pruned.targetPath,
                });
            }
            return 0;
        }
        // 目标集：只更新现存声明面（显式 --target 限定；缺省 = manifest.targets ∩ faces）
        const eff = await effectiveUpdateTargets(targetDir, args);
        warnings.push(...eff.warnings);
        const targetIds = eff.targets;
        const primaryTarget = targetIds[0];
        const plan = await buildUpdatePlan({
            repoRoot: source.repoRoot,
            targetDir,
            forceAgents: args.forceAgents,
            target: primaryTarget,
        });
        plan.warnings.unshift(...warnings);
        plan.blockers.push(...blockers);
        const extraPlans = [];
        for (const id of targetIds.slice(1)) {
            const extra = await buildUpdatePlan({
                repoRoot: source.repoRoot,
                targetDir,
                forceAgents: args.forceAgents,
                target: id,
            });
            extra.warnings.unshift(...warnings);
            extra.blockers.push(...blockers);
            extraPlans.push(extra);
        }
        const allPlans = [plan, ...extraPlans];
        const worst = (values) => {
            if (values.includes("blocked"))
                return "blocked";
            if (values.includes("partial"))
                return "partial";
            if (values.includes("updated"))
                return "updated";
            return "unchanged";
        };
        const predicted = worst(allPlans.map((p) => planStatus(p)));
        reporter.info(`AINDops update：${targetDir}`);
        reporter.info(`源仓库：${source.repoRoot}（${source.pinnedBy}）`);
        for (const p of allPlans) {
            reporter.info(`  宿主 ${p.target}：`);
            for (const line of formatPlanLines(p))
                reporter.info(`    ${line}`);
        }
        const project = {
            path: targetDir,
            repoRoot: source.repoRoot,
            status: predicted,
            actions: allPlans.flatMap((p) => actionsOfPlan(p)),
            warnings: dedupeWarnings(plan.warnings),
            error: null,
            solidify: decisionToOutcome(solidify, args),
        };
        if (args.dryRun) {
            if (args.json) {
                reporter.jsonOut({
                    command: "update",
                    dryRun: true,
                    registry: installs.registryPath(),
                    source: { repoRoot: registry.source.repoRoot },
                    projects: [project],
                    summary: summarize([project]),
                });
            }
            else {
                reporter.info("dry-run：未写入任何内容");
            }
            return args.strict && (predicted === "blocked" || predicted === "partial") ? 1 : 0;
        }
        if (predicted === "blocked") {
            reporter.warn("计划存在阻止项，未执行任何写入");
            reporter.info("结果：blocked");
            if (args.json) {
                reporter.jsonOut({
                    command: "update",
                    dryRun: false,
                    registry: installs.registryPath(),
                    source: { repoRoot: registry.source.repoRoot },
                    projects: [project],
                    summary: summarize([project]),
                });
            }
            return args.strict ? 1 : 0;
        }
        if ((predicted === "updated" || predicted === "partial") && !args.yes) {
            const ok = await confirm("执行以上计划？", false);
            if (!ok) {
                reporter.info("已取消，未写入任何内容");
                if (args.json) {
                    reporter.jsonOut({
                        command: "update",
                        dryRun: false,
                        canceled: true,
                        registry: installs.registryPath(),
                        projects: [project],
                        summary: summarize([project]),
                    });
                }
                return 0;
            }
        }
        // design D1 时序：确认后 pre-commit → applyUpdate → post-commit（pre 失败 → blocked 不 apply，D8）
        const outcome = project.solidify ?? decisionToOutcome(solidify, args);
        const pre = await runPreCommit(targetDir, solidify);
        if (pre.error) {
            reporter.warn(pre.error);
            reporter.info("结果：blocked");
            const blockedProject = {
                ...project,
                status: "blocked",
                error: pre.error,
                solidify: outcome,
            };
            if (args.json) {
                reporter.jsonOut({
                    command: "update",
                    dryRun: false,
                    registry: installs.registryPath(),
                    source: { repoRoot: registry.source.repoRoot },
                    projects: [blockedProject],
                    summary: summarize([blockedProject]),
                });
            }
            return args.strict ? 1 : 0;
        }
        outcome.preCommitSha = pre.sha;
        const appliedResults = [];
        for (const p of allPlans) {
            appliedResults.push(await applyUpdate(p, { forceAgents: args.forceAgents, forceNorms: args.forceNorms }));
        }
        const result = {
            status: worst(appliedResults.map((r) => r.status)),
            actions: appliedResults.flatMap((r) => r.actions),
            warnings: appliedResults.flatMap((r) => r.warnings),
            agentsSha: appliedResults[0]?.agentsSha ?? null,
            agentsBlocked: appliedResults.every((r) => r.agentsBlocked),
        };
        await runPostCommitAndPush(targetDir, solidify, outcome, result.status, result.warnings);
        if (!args.noRegister && result.status !== "blocked") {
            try {
                if (record) {
                    await installs.touch(targetDir, {
                        at: nowIso(),
                        cliVersion: CLI_VERSION,
                        source: sourceIntent,
                    });
                }
                else {
                    await installs.upsert({
                        path: targetDir,
                        at: nowIso(),
                        cliVersion: CLI_VERSION,
                        source: sourceIntent,
                    });
                }
            }
            catch (err) {
                const message = `安装登记失败：${err.message}`;
                reporter.error(message);
                if (args.json) {
                    reporter.jsonOut({
                        command: "update",
                        dryRun: false,
                        registry: installs.registryPath(),
                        projects: [{ ...project, status: result.status, warnings: result.warnings, error: message }],
                        summary: summarize([{ ...project, status: result.status, error: message }]),
                    });
                }
                return 1;
            }
        }
        for (const action of result.actions)
            reporter.info(`  ✓ ${action}`);
        // 固化汇总行（design D1/D3/D4：已固化 SHA / 跳过（非主干）/ push 已推送；失败类走上方警告）
        if (outcome.preCommitSha || outcome.postCommitSha) {
            const parts = [
                outcome.preCommitSha ? `pre ${outcome.preCommitSha}` : null,
                outcome.postCommitSha ? `post ${outcome.postCommitSha}` : null,
            ].filter(Boolean);
            reporter.info(`  固化：${parts.join(" / ")}`);
        }
        else if (outcome.mode === "non-main") {
            reporter.info("  固化：跳过（非主干检出）");
        }
        if (outcome.push === "pushed")
            reporter.info("  push：已推送");
        for (const warning of result.warnings.filter((warning) => !plan.warnings.includes(warning))) {
            reporter.warn(warning);
        }
        reporter.info(`结果：${result.status}`);
        if (args.json) {
            const finalProject = {
                ...project,
                status: result.status,
                actions: actionsOfPlan(plan),
                warnings: dedupeWarnings(result.warnings),
                solidify: outcome,
            };
            reporter.jsonOut({
                command: "update",
                dryRun: false,
                registry: installs.registryPath(),
                source: { repoRoot: registry.source.repoRoot ?? source.repoRoot },
                projects: [finalProject],
                summary: summarize([finalProject]),
            });
        }
        return args.strict && (result.status === "blocked" || result.status === "partial") ? 1 : 0;
    }
    catch (err) {
        reporter.fatal(err.message);
        return 1;
    }
}
// ---- update --all ----
/** 合并多宿主计划/结果状态：blocked > partial > updated > unchanged */
function mergeStatus(values) {
    if (values.includes("blocked"))
        return "blocked";
    if (values.includes("partial"))
        return "partial";
    if (values.includes("updated"))
        return "updated";
    return "unchanged";
}
async function getSourceState(repoRoot, cache) {
    const key = pathKey(repoRoot);
    const cached = cache.get(key);
    if (cached)
        return cached;
    try {
        await validateRepoRoot(repoRoot);
    }
    catch (err) {
        const state = { valid: false, error: err.message };
        cache.set(key, state);
        return state;
    }
    const dirty = await checkSourceDirty(repoRoot);
    const state = {
        valid: true,
        dirty: dirty.dirty,
        unavailable: dirty.unavailable,
        warning: dirty.warning,
    };
    cache.set(key, state);
    return state;
}
async function runUpdateAll(args) {
    const reporter = new Reporter(args.json, "update");
    /** 批量 JSON 项映射（dry-run / 取消 / 最终共用；solidify 为预告或执行结果） */
    const batchProjectJson = (item) => ({
        path: item.path,
        repoRoot: item.repoRoot,
        status: item.status,
        actions: item.actions,
        warnings: dedupeWarnings(item.warnings),
        error: item.error,
        solidify: item.solidify,
    });
    /** 批量逐项预览行：状态 + 固化预告（design D2：计划预览行明示组合语义） */
    const reportBatchItemLine = (item) => {
        reporter.info(`  ${item.status.padEnd(12)} ${item.path}`);
        if (item.worktree)
            reporter.info(`               ${LINKED_WORKTREE_SKIP_REASON}`);
        if (item.solidify?.mode === "on" && item.solidify.preMessage) {
            reporter.info("               固化：将提交检出上全部未提交内容（含在途改动）为 chore 提交");
        }
        else if (item.solidify?.mode === "non-main") {
            reporter.info("               固化：跳过（非主干检出，apply 照常）");
        }
    };
    /** 批量逐项固化结果行（执行后：SHA / 跳过；push 失败类走警告） */
    const reportBatchSolidifyResult = (item) => {
        const s = item.solidify;
        if (!s)
            return;
        if (s.preCommitSha || s.postCommitSha) {
            const parts = [
                s.preCommitSha ? `pre ${s.preCommitSha}` : null,
                s.postCommitSha ? `post ${s.postCommitSha}` : null,
            ].filter(Boolean);
            reporter.info(`               固化：${parts.join(" / ")}`);
        }
        else if (s.mode === "non-main") {
            reporter.info("               固化：跳过（非主干检出）");
        }
        if (s.push === "pushed")
            reporter.info("               push：已推送");
    };
    try {
        if (args.targetExplicit)
            assertTarget(args.target);
        if (args.json && !args.dryRun && !args.yes) {
            throw new Error("--json 且非 --dry-run 时必须同时传 --yes（避免交互提示与 JSON 混流）");
        }
        // 可写预检在读登记之前：HOME 不可用（含 ENOTDIR）先报「不可写」，此即「部署前失败」的可行动诊断
        if (!args.noRegister && !args.dryRun)
            await installs.preflightRegistry();
        const read = await installs.readRegistry();
        const records = [...read.registry.installs].sort((a, b) => pathKey(a.path).localeCompare(pathKey(b.path)));
        if (records.length === 0) {
            if (args.json) {
                reporter.jsonOut({
                    command: "update",
                    dryRun: args.dryRun,
                    registry: installs.registryPath(),
                    projects: [],
                    summary: zeroSummary(),
                });
            }
            else {
                reporter.info("安装登记表为空：没有可更新的项目（--all 不扫描目录）");
            }
            return 0;
        }
        let source;
        if (args.repo)
            source = { repoRoot: await normalizePath(args.repo), pinnedBy: "flag" };
        else if (readRepoEnv() && readRepoEnv().trim().length > 0) {
            source = { repoRoot: await normalizePath(readRepoEnv().trim()), pinnedBy: "env" };
        }
        else if (read.registry.source.repoRoot) {
            source = { repoRoot: read.registry.source.repoRoot, pinnedBy: "registry" };
        }
        else {
            throw new Error("缺少 AINDops 仓库路径：请传 --repo <path>、设置环境变量 AINDOPS_REPO，或先建立全局源（aind init --repo <path>）");
        }
        const sourceCache = new Map();
        const sourceState = await getSourceState(source.repoRoot, sourceCache);
        if (!sourceState.valid) {
            throw new Error(sourceState.error ?? `源仓库无效：${source.repoRoot}`);
        }
        const items = [];
        for (const record of records) {
            const item = {
                record,
                path: record.path,
                repoRoot: source.repoRoot,
                status: "unchanged",
                actions: [],
                warnings: [...read.warnings],
                error: null,
                plan: null,
                writable: false,
                worktree: false,
            };
            items.push(item);
            const presence = await inspectPath(record.path);
            if (presence === "unreachable") {
                item.status = "unreachable";
                item.warnings.push(`路径所在卷不可达，已保留登记：${record.path}`);
                continue;
            }
            if (presence === "missing") {
                item.status = "missing";
                continue;
            }
            if (!args.includeWorktrees) {
                const worktree = await detectLinkedWorktree(record.path);
                if (worktree.warning)
                    item.warnings.push(worktree.warning);
                if (worktree.linked) {
                    item.status = "skipped";
                    item.worktree = true;
                    item.warnings.push(LINKED_WORKTREE_SKIP_REASON);
                    continue;
                }
            }
            if (!(await isInstalledProject(record.path))) {
                item.status = "not-installed";
                continue;
            }
            if (!samePath(source.repoRoot, record.path)) {
                if (sourceState.dirty && !args.allowDirtySource) {
                    item.status = "blocked";
                    item.error = "源仓库 skills/ 有未提交改动，已阻止 apply（可加 --allow-dirty-source 放行）";
                    continue;
                }
                if (sourceState.unavailable && sourceState.warning) {
                    item.warnings.push(sourceState.warning);
                }
            }
            // 检查面扩齐（design D5）：AGENTS.md + 现存宿主装配面
            const targetDirty = await checkTargetDirty(record.path, [
                "AGENTS.md",
                ...(await declaredHostFaces(record.path)),
            ]);
            if (targetDirty.unavailable && targetDirty.warning)
                item.warnings.push(targetDirty.warning);
            // 固化决策（design D1-D4/D8）：逐项档位 + 预检预告文案
            const decision = await planSolidify(record.path, source.repoRoot, args, targetDirty.dirty, targetDirty.unavailable, item.warnings);
            item.solidifyDecision = decision;
            item.solidify = decisionToOutcome(decision, args);
            if (targetDirty.dirty) {
                item.warnings.push("目标项目有未提交改动；CLI 不会执行 git commit / push");
            }
            let batchTargets;
            try {
                const eff = await effectiveUpdateTargets(record.path, args);
                batchTargets = eff.targets;
                item.warnings.push(...eff.warnings);
            }
            catch (err) {
                item.status = "blocked";
                item.error = err.message;
                continue;
            }
            const plans = [];
            for (const id of batchTargets) {
                plans.push(await buildUpdatePlan({
                    repoRoot: source.repoRoot,
                    targetDir: record.path,
                    forceAgents: args.forceAgents,
                    target: id,
                }));
            }
            const plan = plans[0] ?? null;
            item.plan = plan;
            item.plans = plans;
            item.warnings.push(...plans.flatMap((p) => p.warnings));
            item.actions = plans.flatMap((p) => actionsOfPlan(p));
            item.status = mergeStatus(plans.map((p) => planStatus(p)));
            item.writable = item.status === "updated" || item.status === "partial";
        }
        const writable = items.filter((item) => item.writable);
        const prunable = args.noRegister
            ? []
            : items.filter((item) => item.status === "missing" || item.status === "not-installed" || item.worktree);
        const prunePaths = prunable.map((item) => item.path);
        if (args.dryRun) {
            if (args.json) {
                reporter.jsonOut({
                    command: "update",
                    dryRun: true,
                    registry: installs.registryPath(),
                    source: { repoRoot: source.repoRoot },
                    pruneCandidates: prunePaths,
                    pruned: [],
                    projects: items.map(batchProjectJson),
                    summary: summarize(items),
                });
            }
            else {
                reporter.info(`AINDops update --all（dry-run）：${items.length} 项登记，${writable.length} 项待更新${prunable.length > 0 ? `，${prunable.length} 项将清理` : ""}`);
                for (const item of items)
                    reportBatchItemLine(item);
                if (prunable.length > 0)
                    reporter.info(`将清理：${prunePaths.join("、")}`);
                reporter.info(`汇总：${formatSummary(summarize(items))}`);
            }
            return strictFailure(args, items) ? 1 : 0;
        }
        const needsConfirm = writable.length > 0 || prunable.length > 0;
        if (needsConfirm && !args.yes) {
            reporter.info(`AINDops update --all：${items.length} 项登记，${writable.length} 项待更新${prunable.length > 0 ? `，${prunable.length} 项将清理` : ""}`);
            for (const item of items)
                reportBatchItemLine(item);
            if (prunable.length > 0)
                reporter.info(`将清理：${prunePaths.join("、")}`);
            const prompt = writable.length > 0
                ? `将更新 ${writable.length} 个项目${prunable.length > 0 ? `、清理 ${prunable.length} 项失效登记` : ""}，确认执行？`
                : `将清理 ${prunable.length} 项失效登记，确认执行？`;
            const ok = await confirm(prompt, false);
            if (!ok) {
                reporter.info("已取消，未写入任何项目");
                if (args.json) {
                    reporter.jsonOut({
                        command: "update",
                        dryRun: false,
                        canceled: true,
                        registry: installs.registryPath(),
                        projects: items.map(batchProjectJson),
                        summary: summarize(items),
                    });
                }
                return 0;
            }
        }
        // 先批量清理失效项（单次登记表写）；失败则不开始任何 apply
        if (prunable.length > 0) {
            try {
                await installs.remove(prunePaths);
            }
            catch (err) {
                throw new Error(`清理失效登记失败：${err.message}`);
            }
            for (const item of prunable)
                item.status = "pruned";
        }
        let registrationFailed = false;
        for (const item of items) {
            if (registrationFailed) {
                if (item.writable || item.status === "unchanged") {
                    item.status = "skipped";
                    item.warnings.push("登记表写入失败，未执行后续项目");
                }
                continue;
            }
            if (item.status === "missing" ||
                item.status === "not-installed" ||
                item.status === "pruned" ||
                item.status === "unreachable" ||
                item.status === "skipped" ||
                item.status === "blocked") {
                continue;
            }
            if (!item.plan)
                continue;
            if (item.writable) {
                const decision = item.solidifyDecision;
                const outcome = item.solidify ?? decisionToOutcome(decision ?? { mode: "off", dirty: false, preMessage: null, postMessage: null }, args);
                try {
                    // 固化 pre（design D1：确认后、apply 前；失败 → 该项目 blocked，隔离继续，D8）
                    const pre = await runPreCommit(item.record.path, decision);
                    if (pre.error) {
                        item.status = "blocked";
                        item.error = pre.error;
                        item.solidify = outcome;
                        continue;
                    }
                    outcome.preCommitSha = pre.sha;
                    const appliedResults = [];
                    for (const p of item.plans ?? (item.plan ? [item.plan] : [])) {
                        appliedResults.push(await applyUpdate(p, {
                            forceAgents: args.forceAgents,
                            forceNorms: args.forceNorms,
                        }));
                    }
                    const result = {
                        status: mergeStatus(appliedResults.map((r) => r.status)),
                        actions: appliedResults.flatMap((r) => r.actions),
                        warnings: appliedResults.flatMap((r) => r.warnings),
                        agentsSha: appliedResults[0]?.agentsSha ?? null,
                        agentsBlocked: appliedResults.every((r) => r.agentsBlocked),
                    };
                    item.status = result.status;
                    item.warnings.push(...result.warnings);
                    item.error = null;
                    // 固化 post + 可选 push（design D1/D4；失败记警告，不改 status，不回滚 apply）
                    await runPostCommitAndPush(item.record.path, decision, outcome, result.status, item.warnings);
                    // 非主干检出：apply 有写入 → 升级产物需手工提交（design D3）
                    if (decision?.mode === "non-main" &&
                        (result.status === "updated" || result.status === "partial")) {
                        item.warnings.push(SOLIDIFY_NON_MAIN_APPLY_WARNING);
                    }
                }
                catch (err) {
                    item.status = "failed";
                    item.error = `apply 失败：${err.message}`;
                    continue;
                }
                item.solidify = outcome;
            }
            if (!args.noRegister && item.status !== "blocked" && item.status !== "failed") {
                try {
                    await installs.touch(item.record.path, {
                        at: nowIso(),
                        cliVersion: CLI_VERSION,
                    });
                }
                catch (err) {
                    item.error = `安装登记失败：${err.message}`;
                    registrationFailed = true;
                }
            }
        }
        if (args.json) {
            reporter.jsonOut({
                command: "update",
                dryRun: false,
                registry: installs.registryPath(),
                source: { repoRoot: source.repoRoot },
                pruneCandidates: prunePaths,
                pruned: prunable.map((item) => item.path),
                projects: items.map(batchProjectJson),
                summary: summarize(items),
            });
        }
        else {
            reporter.info(`AINDops update --all：${items.length} 项登记`);
            for (const item of items) {
                reporter.info(`  ${item.status.padEnd(12)} ${item.path}`);
                reportBatchSolidifyResult(item);
                if (item.error)
                    reporter.warn(`${item.path}：${item.error}`);
                for (const warning of dedupeWarnings(item.warnings))
                    reporter.warn(`${item.path}：${warning}`);
            }
            reporter.info(`汇总：${formatSummary(summarize(items))}`);
        }
        const failed = items.some((item) => item.status === "failed") || registrationFailed;
        if (failed)
            return 1;
        return strictFailure(args, items) ? 1 : 0;
    }
    catch (err) {
        reporter.fatal(err.message);
        return 1;
    }
}
function formatSummary(summary) {
    return Object.entries(summary)
        .filter(([key]) => key !== "total")
        .map(([key, value]) => `${key} ${value}`)
        .join("，");
}
function strictFailure(args, items) {
    if (!args.strict)
        return false;
    return items.some((item) => item.status === "blocked" ||
        item.status === "partial" ||
        item.status === "unreachable" ||
        item.status === "failed");
}
export async function runUpdate(args) {
    return args.all ? runUpdateAll(args) : runUpdateOne(args);
}
// ---- list ----
export async function runList(args) {
    const reporter = new Reporter(args.json, "list");
    try {
        const read = await installs.readRegistry();
        for (const warning of read.warnings)
            reporter.warn(warning);
        const records = [...read.registry.installs].sort((a, b) => pathKey(a.path).localeCompare(pathKey(b.path)));
        let sourceWarning = null;
        const globalSource = read.registry.source.repoRoot;
        if (globalSource) {
            try {
                await validateRepoRoot(globalSource);
            }
            catch (err) {
                sourceWarning = err.message;
            }
        }
        const result = [];
        for (const record of records) {
            const presence = await inspectPath(record.path);
            const status = presence === "unreachable"
                ? "unreachable"
                : presence === "missing"
                    ? "missing"
                    : (await isInstalledProject(record.path))
                        ? "ok"
                        : "not-installed";
            result.push({
                path: record.path,
                ...(read.fileVersion === installs.LEGACY_REGISTRY_VERSION
                    ? { repoRoot: read.legacyRepoRoots[pathKey(record.path)] ?? null }
                    : {}),
                registeredAt: record.registeredAt,
                lastUpdatedAt: record.lastUpdatedAt,
                cliVersion: record.cliVersion,
                status,
                warnings: [],
            });
        }
        if (args.json) {
            reporter.jsonOut({
                command: "list",
                registry: installs.registryPath(),
                version: read.fileVersion,
                source: { repoRoot: globalSource },
                sourceWarning,
                installs: result,
            });
            return 0;
        }
        if (result.length === 0) {
            reporter.info(`安装登记表：${installs.registryPath()}`);
            reporter.info(`结构版本：${read.fileVersion ?? "（文件不存在）"}`);
            reporter.info("安装登记表为空");
            if (sourceWarning)
                reporter.warn(sourceWarning);
            return 0;
        }
        reporter.info(`安装登记表：${installs.registryPath()}`);
        reporter.info(`结构版本：${read.fileVersion ?? "（文件不存在）"}${read.fileVersion === installs.LEGACY_REGISTRY_VERSION ? "（下次写入时迁移到 v2）" : ""}`);
        reporter.info(`全局源：${globalSource ?? "（未设置）"}`);
        for (const item of result) {
            reporter.info(`${item.status.padEnd(12)} ${item.path}`);
            if ("repoRoot" in item)
                reporter.info(`  repoRoot：${item.repoRoot}`);
            reporter.info(`  registeredAt：${item.registeredAt}  lastUpdatedAt：${item.lastUpdatedAt}  cliVersion：${item.cliVersion}`);
        }
        if (sourceWarning)
            reporter.warn(sourceWarning);
        return 0;
    }
    catch (err) {
        reporter.fatal(err.message);
        return 1;
    }
}
// ---- forget ----
export async function runForget(args) {
    const reporter = new Reporter(args.json, "forget");
    try {
        const result = await installs.remove(args.paths);
        if (args.json) {
            reporter.jsonOut({
                command: "forget",
                removed: result.removed,
                notFound: result.notFound,
            });
            return 0;
        }
        for (const removed of result.removed)
            reporter.info(`已移除登记：${removed}`);
        for (const notFound of result.notFound)
            reporter.info(`未登记（no-op）：${notFound}`);
        if (result.removed.length === 0)
            reporter.info("未移除任何登记项");
        return 0;
    }
    catch (err) {
        reporter.fatal(err.message);
        return 1;
    }
}
export { formatPlanLines, formatSummary, summarize };
