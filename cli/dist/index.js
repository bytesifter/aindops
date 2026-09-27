#!/usr/bin/env node
// AndOps CLI 入口：命令分发
import * as path from "node:path";
import { deploy, assertTarget } from "./opencode.js";
const REPO_DEFAULT = "D:/code/myagents.md";
function usage() {
    return `AndOps — AI Native for DevOps 自举安装器

用法:
  and install <target-project> [--target opencode] [--repo <path>] [--yes]
      将 AGENTS.md、and-* skill 命令、skills 配置部署到目标项目
  and update [--target opencode] [--repo <path>] [--yes]
      重跑部署逻辑，更新到仓库最新状态
  and --help / --version

选项:
  --target <agent>  目标 agent（默认 opencode；多 agent 扩展预留）
  --repo <path>     AndOps 仓库根目录（默认 ${REPO_DEFAULT}）
  --yes             跳过交互确认
`;
}
function parseArgs(argv) {
    const args = { command: "", targetDir: null, target: "opencode", repo: REPO_DEFAULT, yes: false };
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
    if (positional.length > 1)
        args.targetDir = positional[1];
    return args;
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
            case "install": {
                assertTarget(args.target);
                if (!args.targetDir) {
                    throw new Error("install 需要目标项目路径：and install <target-project>");
                }
                const repoRoot = path.resolve(args.repo);
                const opts = {
                    repoRoot,
                    targetDir: path.resolve(args.targetDir),
                    yes: args.yes,
                };
                const results = await deploy(opts);
                results.forEach((r) => process.stdout.write(`  ✓ ${r}\n`));
                return;
            }
            case "update": {
                assertTarget(args.target);
                // update 以当前目录为目标（已安装环境刷新）
                const repoRoot = path.resolve(args.repo);
                const opts = {
                    repoRoot,
                    targetDir: path.resolve(process.cwd()),
                    yes: args.yes,
                };
                const results = await deploy(opts);
                results.forEach((r) => process.stdout.write(`  ✓ ${r}\n`));
                return;
            }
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
