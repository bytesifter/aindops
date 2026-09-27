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
  // 写操作确认门禁：无 --yes 时请求确认
  const ok = await confirm(`将在 ${dst} 生成 AndOps 指针，确认？`, opts.yes);
  if (!ok) return `AGENTS.md：未确认，跳过生成`;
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

/** 写后验证：确认 skills 字段仍存在且数组闭合（轻量，避免 JSONC 注释/URL 干扰） */
async function isValidJsonc(file: string): Promise<boolean> {
  try {
    const raw = await fs.readFile(file, "utf8");
    // 验证 skills 数组结构：存在且数组闭合（不整体解析，避免 // 在 URL 中被误剥）
    const skillsRe = /"skills"\s*:\s*\[[\s\S]*?\]/;
    if (!skillsRe.test(raw)) return false;
    // 简单括号平衡检查：确保大括号/方括号配对（防明显损坏）
    let depth = 0;
    for (const ch of raw) {
      if (ch === "{" || ch === "[") depth++;
      else if (ch === "}" || ch === "]") depth--;
      if (depth < 0) return false;
    }
    return depth === 0;
  } catch {
    return false;
  }
}

/** 写配置（含确认门禁 + 写后验证回滚）：conflict 为 null 表示追加场景，确认信息单独给 */
async function writeConfigSafely(opts: DeployOptions, cfg: string, updated: string, backup: string, msg: string): Promise<string> {
  const ok = await confirm(`将修改 opencode 全局配置 ${cfg}（${msg}），确认？`, opts.yes);
  if (!ok) return `skills：未确认，跳过配置修改`;
  await fs.writeFile(backup, await fs.readFile(cfg, "utf8"), "utf8");
  await fs.writeFile(cfg, updated, "utf8");
  if (!(await isValidJsonc(cfg))) {
    // 写后损坏：回滚备份
    await fs.writeFile(cfg, await fs.readFile(backup, "utf8"), "utf8");
    return `skills：配置写入后校验失败，已回滚备份（${backup}）`;
  }
  return `${msg}（备份 ${backup}）`;
}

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
    const inserted = raw.replace(/^\s*\{/, `{\n  "skills": ["${repoSkillsPath}"],`);
    return writeConfigSafely(opts, cfg, inserted, backup, `已在 ${cfg} 顶层添加 ["${repoSkillsPath}"]`);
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
  const updated = raw.replace(skillsKeyRe, `"skills": ${newArray}`);
  return writeConfigSafely(opts, cfg, updated, backup, `已向 ${cfg} 追加 "${repoSkillsPath}"`);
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
