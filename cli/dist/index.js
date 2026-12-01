#!/usr/bin/env node
// AINDops CLI 入口：参数解析与命令分发
import { parseArgs, usage } from "./args.js";
import { runForget, runInit, runList, runUpdate } from "./commands.js";
import { runUpgrade } from "./upgrade.js";
import { CLI_VERSION } from "./version.js";
function peekCommand(argv) {
    for (const token of argv) {
        if (!token.startsWith("-"))
            return token;
    }
    return null;
}
function isJsonRequested(argv) {
    return argv.includes("--json");
}
async function main() {
    const argv = process.argv.slice(2);
    let args;
    try {
        args = parseArgs(argv);
    }
    catch (err) {
        const message = err.message;
        if (isJsonRequested(argv)) {
            process.stdout.write(JSON.stringify({ command: peekCommand(argv), ok: false, error: { message } }, null, 2) + "\n");
        }
        process.stderr.write(`✗ ${message}\n`);
        process.exitCode = 1;
        return;
    }
    switch (args.command) {
        case "help":
            process.stdout.write(usage());
            return;
        case "version":
            process.stdout.write(`${CLI_VERSION}\n`);
            return;
        case "init":
            process.exitCode = await runInit(args);
            return;
        case "update":
            process.exitCode = await runUpdate(args);
            return;
        case "list":
            process.exitCode = await runList(args);
            return;
        case "forget":
            process.exitCode = await runForget(args);
            return;
        case "upgrade":
            process.exitCode = await runUpgrade(args);
            return;
    }
}
main();
