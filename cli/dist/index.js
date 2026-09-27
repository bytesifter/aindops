#!/usr/bin/env node
// AndOps CLI 入口：命令分发
import * as path from "node:path";
import { promises as fs } from "node:fs";
import { deploy, assertTarget } from "./opencode.js";
const ANDOPS_REPO_ENV = "ANDOPS_REPO";
function usage() {
    return `AndOps — AI Native for DevOps 自举安装器

用法:
  and install [--target opencode] [--repo <path>] [--yes]
      在【当前目录】（目标项目内）执行：生成 AGENTS.md 指针、部署 and-* skill 命令、配置 skills 数组
  and update [--target opencode] [--repo <path>] [--yes]
      重跑部署逻辑，更新到仓库最新状态
  and --help / --version

选项:
  --target <agent>  目标 agent（默认 opencode；多 agent 扩展预留）
  --repo <path>     AndOps 仓库根目录（缺省读环境变量 ${ANDOPS_REPO_ENV}）
  --yes             跳过交互确认
`;
}
function parseArgs(argv) {
    const args = { command: "", target: "opencode", repo: null, yes: false };
    const positional = [];
    for (let i = 0; i < argv.length; i++) {
        const a = argv[i];
        if (a === "--target")
            args.target = argv[++i];
        else if (a.startsWith("--target="))
            args.target = a.slice("--target=".length);
        else if (a === "--repo")
            args.repo = argv[++i];
        else if (a.startsWith("--repo="))
            args.repo = a.slice("--repo=".length);
        else if (a === "--yes" || a === "-y")
            args.yes = true;
        else if (a === "--help" || a === "-h")
            args.command = "help";
        else if (a === "--version" || a === "-v")
            args.command = "version";
        else
            positional.push(a);
    }
    if (positional.length > 0)
        args.command = positional[0];
    return args;
}
/** 解析 AndOps 仓库根：--repo 优先，缺省读环境变量 ANDOPS_REPO，皆缺报错 */
function resolveRepo(args) {
    if (args.repo)
        return path.resolve(args.repo);
    const envRepo = process.env[ANDOPS_REPO_ENV];
    if (envRepo)
        return path.resolve(envRepo);
    throw new Error(`缺少 AndOps 仓库路径：请传 --repo <path> 或设置环境变量 ${ANDOPS_REPO_ENV}`);
}
/** 目标目录有效性校验：存在 / 是目录 / 可读可写 */
async function assertValidTarget(targetDir) {
    let stat;
    try {
        stat = await fs.stat(targetDir);
    }
    catch {
        throw new Error(`目标目录不存在或不可访问：${targetDir}`);
    }
    if (!stat.isDirectory()) {
        throw new Error(`目标不是目录：${targetDir}`);
    }
    // 可写探测：尝试在目录内创建临时文件
    const probe = path.join(targetDir, `.andops-write-test-${Date.now()}`);
    try {
        await fs.writeFile(probe, "", "utf8");
        await fs.unlink(probe);
    }
    catch {
        throw new Error(`目标目录不可写：${targetDir}`);
    }
}
/** AndOps 仓库可信度校验：须含 cli/templates/AGENTS.md.template */
async function assertValidRepo(repoRoot) {
    const marker = path.join(repoRoot, "cli", "templates", "AGENTS.md.template");
    try {
        await fs.access(marker);
    }
    catch {
        throw new Error(`不是有效的 AndOps 仓库（缺 ${marker}）：${repoRoot}`);
    }
}
/** 源仓库防护：目标 == AndOps 仓库根时拒绝 */
function assertNotSourceRepo(targetDir, repoRoot) {
    if (path.resolve(targetDir) === path.resolve(repoRoot)) {
        throw new Error(`这是 AndOps 源仓库，无需 install；请到目标项目目录执行`);
    }
}
async function runDeploy(args) {
    assertTarget(args.target);
    const repoRoot = resolveRepo(args);
    const targetDir = path.resolve(process.cwd());
    await assertValidRepo(repoRoot);
    await assertValidTarget(targetDir);
    assertNotSourceRepo(targetDir, repoRoot);
    const opts = { repoRoot, targetDir, yes: args.yes };
    const results = await deploy(opts);
    results.forEach((r) => process.stdout.write(`  ✓ ${r}\n`));
}
async function main() {
    const args = parseArgs(process.argv.slice(2));
    try {
        switch (args.command) {
            case "help":
                process.stdout.write(usage());
                return;
            case "version":
                process.stdout.write("0.1.0\n");
                return;
            case "install":
                await runDeploy(args);
                return;
            case "update":
                await runDeploy(args);
                return;
            default:
                process.stdout.write(usage());
                process.exitCode = 1;
        }
    }
    catch (err) {
        process.stderr.write(`✗ ${err.message}\n`);
        process.exitCode = 1;
    }
}
main();
