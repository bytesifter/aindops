import assert from "node:assert/strict";
// 测试辅助：临时项目 / fake AINDops 源仓库 / 临时 AINDOPS_HOME / CLI spawn / 目录快照
import { execFile } from "node:child_process";
import { promises as fs } from "node:fs";
import * as os from "node:os";
import * as path from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);

export const CLI_DIR = path.resolve(fileURLToPath(new URL("..", import.meta.url)));
export const BIN = path.join(CLI_DIR, "bin", "aind.js");
export const TEMPLATES_DIR = path.join(CLI_DIR, "templates");

export async function tempDir(prefix = "aindops-test-") {
  return fs.mkdtemp(path.join(os.tmpdir(), prefix));
}

export async function cleanup(...dirs) {
  await Promise.all(dirs.map((dir) => fs.rm(dir, { recursive: true, force: true }).catch(() => undefined)));
}

/** fake AINDops 源仓库：模板 + skills/aind-foo + skills/_shared */
export async function makeFakeRepo(root) {
  const templates = path.join(root, "cli", "templates");
  await fs.mkdir(templates, { recursive: true });
  for (const name of ["AGENTS.md.template", "command.md", "aindops.yaml.template"]) {
    await fs.copyFile(path.join(TEMPLATES_DIR, name), path.join(templates, name));
  }
  await fs.mkdir(path.join(root, "skills", "aind-foo"), { recursive: true });
  await fs.writeFile(
    path.join(root, "skills", "aind-foo", "SKILL.md"),
    "---\ndescription: foo skill\n---\n\n# foo\n",
    "utf8",
  );
  await fs.mkdir(path.join(root, "skills", "_shared", "references"), { recursive: true });
  await fs.writeFile(path.join(root, "skills", "_shared", "util.md"), "shared\n", "utf8");
  await fs.writeFile(path.join(root, "skills", "_shared", "references", "contract.md"), "contract\n", "utf8");
  return root;
}

export async function makeProject(root) {
  await fs.mkdir(root, { recursive: true });
  return root;
}

export async function makeHome(root) {
  await fs.mkdir(root, { recursive: true });
  return root;
}

export function cleanEnv(extra = {}) {
  const env = { ...process.env };
  delete env.AINDOPS_REPO;
  delete env.AINDOPS_HOME;
  return { ...env, ...extra };
}

/** 核心：跑一个 node 子进程，返回码 + 被杀诊断（signal / killed / durationMs；F-170 诊断面） */
export async function runNode(args, options = {}) {
  const env = cleanEnv({
    ...(options.home ? { AINDOPS_HOME: options.home } : {}),
    ...(options.env ?? {}),
  });
  const timeout = options.timeout ?? 30000;
  const startedAt = Date.now();
  return new Promise((resolve, reject) => {
    const child = execFile(
      process.execPath,
      args,
      { cwd: options.cwd ?? CLI_DIR, env, windowsHide: true, timeout },
      (error, stdout, stderr) => {
        const durationMs = Date.now() - startedAt;
        if (error && typeof error.code === "string") {
          reject(error);
          return;
        }
        // 三态必须分开（回归护栏）：① 正常退出 code=0；② **正常非零退出** code 为数字（业务错误路径，
        // 语义不变，绝不可被诊断改造吞成 null）；③ 被杀（超时 SIGTERM / OOM SIGKILL）code=null——
        // 只有这一态才写诊断行，避免把「业务失败」误标为「被环境杀」。
        const code = error ? error.code : 0;
        if (typeof code === "number") {
          resolve({ code, signal: error?.signal ?? null, killed: false, durationMs, stdout, stderr });
          return;
        }
        const signal = error?.signal ?? null;
        const killed = Boolean(error?.killed);
        const diag = `signal=${signal ?? "null"} killed=${killed} durationMs=${durationMs} timeoutMs=${timeout}`;
        resolve({
          code: null,
          signal,
          killed,
          durationMs,
          stdout,
          stderr: `${stderr ? `${stderr}\n` : ""}[runner-diagnostics] ${diag}`,
        });
      },
    );
    if (options.input !== undefined) {
      child.stdin?.end(options.input);
    }
  });
}

/** spawn CLI（不依赖全局 and），显式清理 ANDOPS_* 环境变量 */
export async function runCli(args, options = {}) {
  return runNode([BIN, ...args], options);
}

/** 断言退出码：失败消息默认带 stderr（含 [runner-diagnostics]），使「被环境杀」与「业务失败」在 junit 里可读 */
export function assertCode(result, expected, extra = "") {
  const detail = [extra, result?.stderr].filter(Boolean).join("\n");
  assert.equal(result?.code, expected, detail);
}

export async function readJsonFile(file) {
  return JSON.parse(await fs.readFile(file, "utf8"));
}

export async function readRegistry(home) {
  return readJsonFile(path.join(home, "installs.json"));
}

export async function writeRegistry(home, value) {
  await fs.mkdir(home, { recursive: true });
  await fs.writeFile(path.join(home, "installs.json"), JSON.stringify(value, null, 2) + "\n", "utf8");
}

/** 递归目录快照：路径 → 文件内容（目录记 `<dir>`），用于断言零写入 */
export async function snapshotTree(root) {
  const out = {};
  async function walk(dir, rel) {
    let entries;
    try {
      entries = await fs.readdir(dir, { withFileTypes: true });
    } catch {
      return;
    }
    entries.sort((a, b) => a.name.localeCompare(b.name));
    for (const entry of entries) {
      const relative = rel ? `${rel}/${entry.name}` : entry.name;
      if (entry.isDirectory()) {
        out[`${relative}/`] = "<dir>";
        await walk(path.join(dir, entry.name), relative);
      } else {
        out[relative] = await fs.readFile(path.join(dir, entry.name), "utf8").catch(() => "<binary>");
      }
    }
  }
  await walk(root, "");
  return out;
}

export async function git(cwd, args) {
  const { stdout } = await execFileAsync("git", ["-C", cwd, ...args], { windowsHide: true });
  return stdout;
}

export async function initGit(dir) {
  await git(dir, ["init"]);
  await git(dir, ["config", "user.email", "test@example.com"]);
  await git(dir, ["config", "user.name", "AINDops Test"]);
  await git(dir, ["add", "."]);
  await git(dir, ["commit", "-m", "init"]);
}

export async function gitAvailable() {
  try {
    await execFileAsync("git", ["--version"], { windowsHide: true });
    return true;
  } catch {
    return false;
  }
}
