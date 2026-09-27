// opencode 目标适配器：AGENTS.md 指针、command 部署、skills 拷贝（部署到目标项目 .opencode/）
import { promises as fs } from "node:fs";
import * as path from "node:path";
import { createInterface } from "node:readline";
import { SKILLS } from "./registry.js";

export interface DeployOptions {
  /** AndOps 仓库根目录 */
  repoRoot: string;
  /** 目标项目目录 */
  targetDir: string;
  /** 是否跳过确认（非交互） */
  yes: boolean;
  /** 部署模式：init（全新接入）或 update（幂等刷新） */
  mode: "init" | "update";
}

/** 目标项目 .opencode 目录 */
function projectOpendir(targetDir: string): string {
  return path.join(targetDir, ".opencode");
}

/** 目标项目 .opencode/commands 目录 */
function projectCommandsDir(targetDir: string): string {
  return path.join(projectOpendir(targetDir), "commands");
}

/** 目标项目 .opencode/skills 目录 */
function projectSkillsDir(targetDir: string): string {
  return path.join(projectOpendir(targetDir), "skills");
}

/** 交互确认（非交互时按 yes 决定） */
async function confirm(question: string, yes: boolean): Promise<boolean> {
  if (yes) return true;
  const rl = createInterface({ input: process.stdin, output: process.stderr });
  return new Promise((resolve) => {
    rl.question(`${question} [y/N] `, (ans) => {
      rl.close();
      resolve(ans.trim().toLowerCase() === "y");
    });
  });
}

/** 递归拷贝目录（副本非符号链接） */
async function copyDir(src: string, dst: string): Promise<void> {
  await fs.mkdir(dst, { recursive: true });
  const entries = await fs.readdir(src, { withFileTypes: true });
  for (const entry of entries) {
    const srcPath = path.join(src, entry.name);
    const dstPath = path.join(dst, entry.name);
    if (entry.isDirectory()) {
      await copyDir(srcPath, dstPath);
    } else {
      await fs.copyFile(srcPath, dstPath);
    }
  }
}

/** 是否 AndOps 源仓库：目标目录 == 仓库根 */
function isSourceRepo(targetDir: string, repoRoot: string): boolean {
  return path.resolve(targetDir) === path.resolve(repoRoot);
}

// ---- AGENTS.md 指针生成（模板渲染） ----

export async function copyAgentsMd(opts: DeployOptions): Promise<string> {
  // 源仓库跳过：源仓库已有权威 AGENTS.md，不生成指向自己的指针（不 throw、不覆盖）
  if (isSourceRepo(opts.targetDir, opts.repoRoot)) {
    return `AGENTS.md：源仓库跳过（目标即 AndOps 源仓库，已有权威路由表）`;
  }
  const templatePath = path.join(opts.repoRoot, "cli", "templates", "AGENTS.md.template");
  let template: string;
  try {
    template = await fs.readFile(templatePath, "utf8");
  } catch {
    throw new Error(`AGENTS.md 模板缺失（${templatePath}），请确认 AndOps 仓库包含 cli/templates/AGENTS.md.template`);
  }
  const dst = path.join(opts.targetDir, "AGENTS.md");
  const exists = await fs
    .access(dst)
    .then(() => true)
    .catch(() => false);
  if (exists && opts.mode === "init") {
    // init：中断该步骤，提示人工处理（不覆盖、不询问、不合并）
    throw new Error(`目标 ${dst} 已存在 AGENTS.md，请人工先处理（本 CLI 不自动覆盖）；处理后可重试`);
  }
  const projectName = path.basename(opts.targetDir);
  const repoPath = path.resolve(opts.repoRoot).replace(/\\/g, "/");
  const content = template
    .replaceAll("{{PROJECT_NAME}}", projectName)
    .replaceAll("{{ANDOPS_REPO}}", repoPath);
  // 写操作确认门禁：无 --yes 时请求确认（update 已存在时提示覆盖）
  const action = exists && opts.mode === "update" ? "刷新覆盖" : "生成";
  const ok = await confirm(`将在 ${dst} ${action} AndOps 指针，确认？`, opts.yes);
  if (!ok) return `AGENTS.md：未确认，跳过${action}`;
  await fs.mkdir(opts.targetDir, { recursive: true });
  await fs.writeFile(dst, content, "utf8");
  return `AGENTS.md：已${action}指针 ${dst}（指向 ${repoPath}/AGENTS.md）`;
}

// ---- command 生成与部署（目标项目 .opencode/commands/） ----

export async function deployCommands(opts: DeployOptions): Promise<string[]> {
  const templatePath = path.join(opts.repoRoot, "cli", "templates", "command.md");
  let template: string;
  try {
    template = await fs.readFile(templatePath, "utf8");
  } catch {
    return ["command：模板缺失（cli/templates/command.md），跳过"];
  }
  const dir = projectCommandsDir(opts.targetDir);
  await fs.mkdir(dir, { recursive: true });
  const results: string[] = [];
  for (const skill of SKILLS) {
    const content = template
      .replaceAll("{{SKILL_ID}}", skill.id)
      .replaceAll("{{DESCRIPTION}}", skill.description);
    const dst = path.join(dir, `${skill.id}.md`);
    await fs.writeFile(dst, content, "utf8");
    results.push(`command：${skill.id}.md 已部署到 ${dst}`);
  }
  return results;
}

// ---- skills 拷贝部署（目标项目 .opencode/skills/） ----

export async function copySkills(opts: DeployOptions): Promise<string[]> {
  const srcDir = path.join(opts.repoRoot, "skills");
  const dstDir = projectSkillsDir(opts.targetDir);
  let entries: string[];
  try {
    entries = (await fs.readdir(srcDir, { withFileTypes: true }))
      .filter((e) => e.isDirectory())
      .map((e) => e.name);
  } catch {
    return ["skills：仓库 skills/ 目录不可访问，跳过"];
  }
  // 拷贝全部 and-* 目录与共享模块 _shared/
  const targets = entries.filter((n) => n.startsWith("and-") || n === "_shared");
  await fs.mkdir(dstDir, { recursive: true });
  const results: string[] = [];
  for (const name of targets) {
    const src = path.join(srcDir, name);
    const dst = path.join(dstDir, name);
    await copyDir(src, dst);
    results.push(`skills：${name}/ 已拷贝到 ${dst}`);
  }
  return results;
}

// ---- target 校验 ----

export const SUPPORTED_TARGETS = ["opencode"] as const;

export function assertTarget(target: string): void {
  if (!SUPPORTED_TARGETS.includes(target as (typeof SUPPORTED_TARGETS)[number])) {
    throw new Error(`目标 agent "${target}" 暂不支持，当前仅支持: ${SUPPORTED_TARGETS.join(", ")}`);
  }
}

/** 部署主流程（init 与 update 共用） */
export async function deploy(opts: DeployOptions): Promise<string[]> {
  const results: string[] = [];
  results.push(await copyAgentsMd(opts));
  results.push(...(await deployCommands(opts)));
  results.push(...(await copySkills(opts)));
  return results;
}
