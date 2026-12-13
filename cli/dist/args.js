// CLI 参数解析：按命令限定合法 flag，拒绝未知参数与不适用组合
import { CLI_VERSION } from "./version.js";
export class UsageError extends Error {
    constructor(message) {
        super(message);
        this.name = "UsageError";
    }
}
const VALUE_FLAGS = new Set(["--target", "--repo", "--project"]);
const BOOL_FLAGS = new Map([
    ["--yes", "--yes"],
    ["-y", "--yes"],
    ["--no-register", "--no-register"],
    ["--all", "--all"],
    ["--include-worktrees", "--include-worktrees"],
    ["--force-agents", "--force-agents"],
    ["--force-norms", "--force-norms"],
    ["--strict", "--strict"],
    ["--dry-run", "--dry-run"],
    ["--json", "--json"],
    ["--allow-dirty-source", "--allow-dirty-source"],
    ["--solidify", "--solidify"],
    ["--no-solidify", "--no-solidify"],
    ["--push", "--push"],
    ["--prune-targets", "--prune-targets"],
    ["--home", "--home"],
    ["--help", "--help"],
    ["-h", "--help"],
    ["--version", "--version"],
    ["-v", "--version"],
]);
const ALLOWED = {
    init: new Set(["--target", "--repo", "--yes", "--no-register"]),
    update: new Set([
        "--target",
        "--repo",
        "--yes",
        "--no-register",
        "--all",
        "--include-worktrees",
        "--force-agents",
        "--force-norms",
        "--strict",
        "--dry-run",
        "--json",
        "--allow-dirty-source",
        "--solidify",
        "--no-solidify",
        "--push",
        "--prune-targets",
    ]),
    upgrade: new Set(["--repo", "--yes", "--all", "--dry-run", "--json", "--project", "--home"]),
    list: new Set(["--json"]),
    forget: new Set(["--json"]),
    help: new Set(["--help"]),
    version: new Set(["--version"]),
};
function takeValue(flag, argv, index) {
    const next = index + 1;
    if (next >= argv.length)
        throw new UsageError(`参数 ${flag} 缺少值`);
    const value = argv[next];
    if (value.startsWith("--") || (value.startsWith("-") && value !== "-")) {
        throw new UsageError(`参数 ${flag} 缺少值（下一个 token 是 ${value}）`);
    }
    return { value, next };
}
/** 解析参数；抛 UsageError 表示用法错误（退出 1） */
export function parseArgs(argv) {
    const args = {
        command: "help",
        target: "", // 未显式给出（由命令层按「已有宿主面沿用 / 否则报错要求显式」解析）
        targetExplicit: false,
        repo: null,
        yes: false,
        noRegister: false,
        all: false,
        includeWorktrees: false,
        forceAgents: false,
        forceNorms: false,
        strict: false,
        dryRun: false,
        json: false,
        allowDirtySource: false,
        solidify: true,
        push: false,
        pruneTargets: false,
        projects: [],
        home: false,
        paths: [],
        seen: new Set(),
    };
    const positional = [];
    let helpRequested = false;
    let versionRequested = false;
    let endOfFlags = false;
    for (let i = 0; i < argv.length; i++) {
        const token = argv[i];
        if (endOfFlags) {
            positional.push(token);
            continue;
        }
        if (token === "--") {
            endOfFlags = true;
            continue;
        }
        if (token.startsWith("--")) {
            const eq = token.indexOf("=");
            const flag = eq >= 0 ? token.slice(0, eq) : token;
            const inlineValue = eq >= 0 ? token.slice(eq + 1) : null;
            if (flag === "--skip-worktrees") {
                throw new UsageError("--skip-worktrees 已退役：aind update --all 默认跳过 linked worktree；如需纳入请改用 --include-worktrees");
            }
            if (VALUE_FLAGS.has(flag)) {
                let value;
                if (inlineValue !== null) {
                    if (inlineValue.length === 0)
                        throw new UsageError(`参数 ${flag} 缺少值`);
                    value = inlineValue;
                }
                else {
                    const taken = takeValue(flag, argv, i);
                    value = taken.value;
                    i = taken.next;
                }
                args.seen.add(flag);
                if (flag === "--repo")
                    args.repo = value;
                else if (flag === "--project")
                    args.projects.push(value);
                else {
                    args.target = value;
                    args.targetExplicit = true;
                }
                continue;
            }
            const canonical = BOOL_FLAGS.get(flag);
            if (canonical) {
                if (inlineValue !== null)
                    throw new UsageError(`参数 ${flag} 不接受 = 值`);
                args.seen.add(canonical);
                switch (canonical) {
                    case "--yes":
                        args.yes = true;
                        break;
                    case "--no-register":
                        args.noRegister = true;
                        break;
                    case "--all":
                        args.all = true;
                        break;
                    case "--include-worktrees":
                        args.includeWorktrees = true;
                        break;
                    case "--force-agents":
                        args.forceAgents = true;
                        break;
                    case "--force-norms":
                        args.forceNorms = true;
                        break;
                    case "--strict":
                        args.strict = true;
                        break;
                    case "--dry-run":
                        args.dryRun = true;
                        break;
                    case "--json":
                        args.json = true;
                        break;
                    case "--allow-dirty-source":
                        args.allowDirtySource = true;
                        break;
                    case "--solidify":
                        args.solidify = true;
                        break;
                    case "--no-solidify":
                        args.solidify = false;
                        break;
                    case "--push":
                        args.push = true;
                        break;
                    case "--prune-targets":
                        args.pruneTargets = true;
                        break;
                    case "--home":
                        args.home = true;
                        break;
                    case "--help":
                        helpRequested = true;
                        break;
                    case "--version":
                        versionRequested = true;
                        break;
                }
                continue;
            }
            throw new UsageError(`未知参数：${flag}`);
        }
        if (token.startsWith("-") && token !== "-") {
            const canonical = BOOL_FLAGS.get(token);
            if (!canonical)
                throw new UsageError(`未知参数：${token}`);
            args.seen.add(canonical);
            if (canonical === "--help")
                helpRequested = true;
            else if (canonical === "--version")
                versionRequested = true;
            else if (canonical === "--yes")
                args.yes = true;
            continue;
        }
        positional.push(token);
    }
    if (helpRequested) {
        args.command = "help";
        return args;
    }
    if (versionRequested) {
        args.command = "version";
        return args;
    }
    const [commandToken, ...rest] = positional;
    if (!commandToken)
        throw new UsageError("缺少命令（可用：init / update / list / forget / upgrade）");
    if (!(commandToken in ALLOWED)) {
        throw new UsageError(`未知命令：${commandToken}（可用：init / update / list / forget / upgrade）`);
    }
    const command = commandToken;
    args.command = command;
    if (command === "update" && rest[0] === "all") {
        throw new UsageError("不支持 `aind update all`，请改用 `aind update --all`");
    }
    if (command === "forget") {
        args.paths = rest;
        if (args.paths.length === 0)
            throw new UsageError("aind forget 需要至少一个路径");
    }
    else if (command === "init" || command === "update" || command === "list" || command === "upgrade") {
        if (rest.length > 0) {
            throw new UsageError(`aind ${command} 不接受位置参数：${rest.join(" ")}`);
        }
    }
    const allowed = ALLOWED[command];
    for (const flag of args.seen) {
        if (!allowed.has(flag)) {
            throw new UsageError(`参数 ${flag} 不适用于 aind ${command}`);
        }
    }
    if (args.includeWorktrees && !args.all) {
        throw new UsageError("--include-worktrees 只能与 --all 一起使用");
    }
    if (args.pruneTargets && args.all) {
        throw new UsageError("--prune-targets 只用于单项目 update，[禁止] 与 --all 连用");
    }
    return args;
}
export function usage() {
    return `AINDops — 把研发规范与 AI 执行能力装进项目的自举安装器（v${CLI_VERSION}）

用法:
  aind init [--target opencode|dsh] [--repo <path>] [--yes] [--no-register]
      在【当前目录】首次安装：生成 AGENTS.md 指针、部署 aind-* command（仅 opencode）与 skills 副本
  aind update [--target opencode|dsh] [--repo <path>] [--yes] [--no-register]
             [--force-agents] [--strict] [--json] [--dry-run] [--allow-dirty-source]
             [--prune-targets] [--solidify|--no-solidify] [--push]
      更新当前已安装项目到仓库最新状态（必须先 aind init；只更新已存在的宿主面，安装宿主只走 init）
      固化默认开启：主干检出（master/main）上有未提交内容时先提交现场、升级后再提交产物（--no-solidify 关闭）
  aind update --all [--repo <path>] [--yes] [--include-worktrees] [--force-agents]
             [--strict] [--json] [--dry-run] [--allow-dirty-source] [--no-register]
             [--solidify|--no-solidify] [--push]
      遍历用户级安装登记表，先计划全部再一次确认后逐个更新，并清理失效登记项
      （linked worktree 默认跳过并移出登记表；仅在主工作树更新）
  aind list [--json]
      只读列出安装登记与安装状态
  aind forget <path>... [--json]
      从安装登记表移除指定项目（不删除项目文件，不是排除态）
  aind upgrade (--all | --project <path>... | --repo <path> | --home) [--yes] [--dry-run] [--json]
      一次性迁移旧 aind-* / .andops* 面到 aind-* / .aindops*；下一版移除本命令
  aind --help / --version

选项:
  --target <agent>         目标宿主（默认 opencode；可选 dsh）
  --repo <path>            AINDops 仓库根目录（缺省读环境变量 AINDOPS_REPO；update 还可回退登记表全局源）
  --yes, -y                跳过交互确认
  --no-register            本次不写安装登记表（不新增、不刷新时间戳、不写全局源、不清理失效项）
  --all                    更新安装登记表中的全部项目
  --include-worktrees      与 --all 连用，把 linked worktree 纳入部署（默认跳过并移出登记表）
  --force-agents           覆盖被判为 blocked 的 AGENTS.md（仅 update）
  --force-norms            （已退役，空操作；团队层改走单源指针，仅更新时告警）
  --strict                 存在 blocked / partial / unreachable / failed 时退出 1
  --json                   stdout 输出单一 JSON 文档（update 非 dry-run 需同时 --yes）
  --dry-run                只生成计划，零写入（不确认）
  --allow-dirty-source     源仓库 skills/ 有未提交改动时仍允许 apply
  --solidify               update 固化档（默认开启，显式给出仅用于覆盖 --no-solidify）：
                           主干检出上把升级前现场与升级产物固化为 chore(aindops) 提交（各一提交，可 revert）
  --no-solidify            关闭固化档：回到仅警告、不提交（目标项目未提交内容由用户自行处理）
  --push                   固化提交后推送当前分支至其 upstream（默认不推；非主干检出即使给了也不推）
  --prune-targets          把部署清单 targets 收敛为现存声明面（去掉已卸载宿主；仅 update）
  --project <path>         upgrade 的项目路径（可重复；与 --all / --home 互斥）
  --home                   upgrade 迁移用户主目录 ~/.andops -> ~/.aindops

环境变量:
  AINDOPS_REPO              AINDops 仓库根目录（--repo 优先；仅空源时用于建立全局源；旧名 ANDOPS_REPO 本版兼容读取）
  AINDOPS_HOME              安装登记表目录（默认 ~/.aindops；旧名 ANDOPS_HOME 本版兼容读取）

全局源:
  aind init 与自动登记在全局源为空时种下；仅 aind update --repo <path> 重钉。
  linked worktree 不会被写成全局源，也不能作为部署目标（请在主工作树执行）。
`;
}
