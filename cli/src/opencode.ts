// opencode 目标适配器：AGENTS.md 拷贝、command 部署、skills 数组配置
import { promises as fs } from "node:fs";
import * as path from "node:path";
import { homedir } from "node:os";
import { createInterface } from "node:readline";
import { SKILLS } from "./registry.js";

export interface DeployOptions {
  /** AndOps 仓库根目录 */
  repoRoot: string;
  /** 目标项目目录 */
  targetDir: string;
  /** 是否跳过确认（非交互） */
  yes: boolean;
}

/** opencode 全局配置目录 */
export function opencodeConfigDir(): string {
  return path.join(homedir(), ".config", "opencode");
}

/** opencode 全局 commands 目录 */
export function opencodeCommandsDir(): string {
  return path.join(opencodeConfigDir(), "commands");
}

/** opencode 全局配置文件名（json 或 jsonc） */
async function opencodeConfigFile(): Promise<string | null> {
  const dir = opencodeConfigDir();
  for (const name of ["opencode.jsonc", "opencode.json"]) {
    const p = path.join(dir, name);
    try {
      await fs.access(p);
      return p;
    } catch {
      /* 继续 */
    }
  }
  return null;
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

// ---- AGENTS.md 指针生成（模板渲染） ----

export async function copyAgentsMd(opts: DeployOptions): Promise<string> {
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
  if (exists) {
    throw new Error(`目标 ${dst} 已存在 AGENTS.md，请人工先处理（本 CLI 不自动覆盖）；处理后可重试`);
  }
  const projectName = path.basename(opts.targetDir);
  const repoPath = path.resolve(opts.repoRoot).replace(/\\/g, "/");
  const content = template
    .replaceAll("{{PROJECT_NAME}}", projectName)
    .replaceAll("{{ANDOPS_REPO}}", repoPath);
  await fs.mkdir(opts.targetDir, { recursive: true });
  await fs.writeFile(dst, content, "utf8");
  return `AGENTS.md：已生成指针 ${dst}（指向 ${repoPath}/AGENTS.md）`;
}

// ---- command 生成与部署 ----

export async function deployCommands(opts: DeployOptions): Promise<string[]> {
  const templatePath = path.join(opts.repoRoot, "cli", "templates", "command.md");
  let template: string;
  try {
    template = await fs.readFile(templatePath, "utf8");
  } catch {
    return ["command：模板缺失（cli/templates/command.md），跳过"];
  }
  const dir = opencodeCommandsDir();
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

// ---- skills 数组配置 ----

export async function configureSkills(opts: DeployOptions): Promise<string> {
  const cfg = await opencodeConfigFile();
  if (!cfg) return `skills：未找到 opencode 全局配置（${opencodeConfigDir()}/opencode.json(c)），跳过`;
  const raw = await fs.readFile(cfg, "utf8");
  const repoSkillsPath = path.join(opts.repoRoot, "skills").replace(/\\/g, "/");
  const skillsKeyRe = /"skills"\s*:\s*(\[[\s\S]*?\])/;
  const m = raw.match(skillsKeyRe);
  if (!m) {
    // 顶层无 skills 字段：在首个 { 后插入
    const backup = `${cfg}.bak`;
    await fs.writeFile(backup, raw, "utf8");
    const inserted = raw.replace(/^\s*\{/, `{\n  "skills": ["${repoSkillsPath}"],`);
    await fs.writeFile(cfg, inserted, "utf8");
    return `skills：已在 ${cfg} 顶层添加 ["${repoSkillsPath}"]（备份 ${backup}）`;
  }
  const arrayText = m[1];
  if (arrayText.includes(`"${repoSkillsPath}"`)) {
    return `skills：${cfg} 已含 ${repoSkillsPath}，跳过`;
  }
  // 数组已存在但缺路径：在数组末尾追加
  const lastBracket = arrayText.lastIndexOf("]");
  const inner = arrayText.slice(0, lastBracket).trimEnd();
  const comma = inner.endsWith(",") || inner === "[" ? "" : ",";
  const newArray = `${inner}${comma}\n    "${repoSkillsPath}"\n  ]`;
  const backup = `${cfg}.bak`;
  await fs.writeFile(backup, raw, "utf8");
  const updated = raw.replace(skillsKeyRe, `"skills": ${newArray}`);
  await fs.writeFile(cfg, updated, "utf8");
  return `skills：已向 ${cfg} 追加 "${repoSkillsPath}"（备份 ${backup}）`;
}

// ---- target 校验 ----

export const SUPPORTED_TARGETS = ["opencode"] as const;

export function assertTarget(target: string): void {
  if (!SUPPORTED_TARGETS.includes(target as (typeof SUPPORTED_TARGETS)[number])) {
    throw new Error(`目标 agent "${target}" 暂不支持，当前仅支持: ${SUPPORTED_TARGETS.join(", ")}`);
  }
}

/** 部署主流程（install 与 update 共用） */
export async function deploy(opts: DeployOptions): Promise<string[]> {
  const results: string[] = [];
  results.push(await copyAgentsMd(opts));
  results.push(...(await deployCommands(opts)));
  results.push(await configureSkills(opts));
  return results;
}
