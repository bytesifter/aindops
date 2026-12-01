// opencode 目标适配器：AGENTS.md 指针、command 部署、skills 拷贝、声明面、机器面与部署清单
//
// 本 change 引入 plan / apply 分离：update 先构建只读计划，再一次性确认后执行；
// init 保持原有逐步骤确认的首次安装语义，仅新增 AGENTS 哈希与登记（登记在 commands 层）。
import { promises as fs } from "node:fs";
import { existsSync } from "node:fs";
import type { Dirent } from "node:fs";
import * as path from "node:path";
import { createInterface } from "node:readline";
import { agentsFileExists, classifyAgents, renderAgentsTemplate, sha256, type AgentsClassification } from "./agents.js";
import { commandIdFromFile, pathExists, samePath } from "./paths.js";
import { CLI_VERSION } from "./version.js";
import {
  hasCommandsFace,
  hostProfile,
  HOST_PROFILES,
  isSupportedTarget,
  SUPPORTED_TARGETS,
  type HostProfile,
  type TargetId,
} from "./hosts.js";

export { CLI_VERSION };

export interface DeployOptions {
  /** AINDops 仓库根目录 */
  repoRoot: string;
  /** 目标项目目录 */
  targetDir: string;
  /** 是否跳过确认（非交互） */
  yes: boolean;
  /** 目标宿主（profile id；缺省 opencode） */
  target?: string;
  /** 部署模式：init（全新接入）或 update（同步刷新） */
  mode: "init" | "update";
  /** 覆盖已改的默认值层规范（--force-norms） */
  forceNorms?: boolean;
}

/** 目标项目宿主装配面根目录（按 profile 取） */
function projectOpendir(targetDir: string, profile: HostProfile): string {
  return path.join(targetDir, profile.hostDir);
}

/** 目标项目命令面目录；该宿主无命令面时返回 null */
function projectCommandsDir(targetDir: string, profile: HostProfile): string | null {
  return profile.commandsSubdir === null
    ? null
    : path.join(targetDir, profile.hostDir, profile.commandsSubdir);
}

/** 目标项目技能副本目录 */
function projectSkillsDir(targetDir: string, profile: HostProfile): string {
  return path.join(targetDir, profile.hostDir, profile.skillsSubdir);
}

/** 目标项目机器声明面目录（机器配置标准声明面） */
function projectMachinesDir(targetDir: string, profile: HostProfile): string {
  return path.join(targetDir, profile.hostDir, profile.machinesSubdir);
}

/** 目标项目声明面 aindops.yaml（项目声明面） */
function projectDeclPath(targetDir: string, profile: HostProfile): string {
  return path.join(targetDir, profile.hostDir, "aindops.yaml");
}

/** 部署清单所在宿主目录：新清单 > 旧清单 > 声明面根（含 aindops.yaml）> target 的宿主目录 */
function manifestHostDir(targetDir: string, target: string): string {
  const candidates = Object.values(HOST_PROFILES).map((p) => p.hostDir);   // 清单单一权威：norms/agents-defaults.yaml `hosts` 段
  for (const host of candidates) {
    if (existsSync(path.join(targetDir, host, ".aindops-manifest.json"))) return host;
  }
  for (const host of candidates) {
    // 旧清单（.andops-manifest.json，更名前形态）：兼容识别一版
    if (existsSync(path.join(targetDir, host, ".andops-manifest.json"))) return host;
  }
  for (const host of candidates) {
    if (existsSync(path.join(targetDir, host, "aindops.yaml"))) return host;
  }
  for (const host of candidates) {
    // 旧名声明面（andops.yaml，更名前形态）：兼容识别一版
    if (existsSync(path.join(targetDir, host, "andops.yaml"))) return host;
  }
  return hostProfile(target).hostDir;
}

/** 目标项目部署清单（单份，落在声明面根；见 AGENTS-workbench §六 声明面根） */
export function projectManifestPath(targetDir: string, target: string = "opencode"): string {
  return path.join(targetDir, manifestHostDir(targetDir, target), ".aindops-manifest.json");
}

/** 旧目标项目部署清单路径（迁移窗口兼容读） */
function legacyManifestPath(targetDir: string, target: string = "opencode"): string {
  return path.join(targetDir, manifestHostDir(targetDir, target), ".andops-manifest.json");
}

/** 交互确认（非交互时按 yes 决定） */
export async function confirm(question: string, yes: boolean): Promise<boolean> {
  if (yes) return true;
  const rl = createInterface({ input: process.stdin, output: process.stderr });
  return new Promise((resolve) => {
    rl.question(`${question} [y/N] `, (ans) => {
      rl.close();
      resolve(ans.trim().toLowerCase() === "y");
    });
  });
}

/** 生成物排除判据：`__pycache__` 目录与 `*.pyc` 文件不纳入拷贝与比对 */
function isIgnoredEntry(name: string): boolean {
  return name === "__pycache__" || name.endsWith(".pyc");
}

/** 递归拷贝目录（副本非符号链接；跳过生成物） */
async function copyDir(src: string, dst: string): Promise<void> {
  await fs.mkdir(dst, { recursive: true });
  const entries = await fs.readdir(src, { withFileTypes: true });
  for (const entry of entries) {
    if (isIgnoredEntry(entry.name)) continue;
    const srcPath = path.join(src, entry.name);
    const dstPath = path.join(dst, entry.name);
    if (entry.isDirectory()) {
      await copyDir(srcPath, dstPath);
    } else {
      await fs.copyFile(srcPath, dstPath);
    }
  }
}

/** 递归收集目录下相对文件路径（跳过生成物），供受管子树比对 */
async function listRelFiles(root: string): Promise<Set<string>> {
  const out = new Set<string>();
  async function walk(cur: string, rel: string): Promise<void> {
    let entries: Dirent[];
    try {
      entries = await fs.readdir(cur, { withFileTypes: true });
    } catch {
      return;
    }
    for (const entry of entries) {
      if (isIgnoredEntry(entry.name)) continue;
      const relPath = rel ? `${rel}/${entry.name}` : entry.name;
      if (entry.isDirectory()) {
        await walk(path.join(cur, entry.name), relPath);
      } else if (entry.isFile()) {
        out.add(relPath);
      }
    }
  }
  await walk(root, "");
  return out;
}

/** 自底向上清理空目录（仅删真正空目录），用于回收删除文件后留下的空壳 */
async function removeEmptyDirs(root: string): Promise<void> {
  let entries: Dirent[];
  try {
    entries = await fs.readdir(root, { withFileTypes: true });
  } catch {
    return;
  }
  for (const entry of entries) {
    if (entry.isDirectory()) {
      await removeEmptyDirs(path.join(root, entry.name));
    }
  }
  let remaining: string[];
  try {
    remaining = await fs.readdir(root);
  } catch {
    return;
  }
  if (remaining.length === 0) {
    await fs.rmdir(root).catch(() => undefined);
  }
}

// ---- skill 清单（单一权威：AINDops 仓库 skills/ 目录） ----

/** skill 存在判据：`skills/<name>/` 目录且含 `SKILL.md` */
async function isSkillDir(repoRoot: string, name: string): Promise<boolean> {
  return pathExists(path.join(repoRoot, "skills", name, "SKILL.md"));
}

/** 源仓库 skills/ 目录下的 aind-* skill 目录名清单（含 `SKILL.md` 者；旧 aind-* 用于迁移窗口） */
async function listSourceSkills(repoRoot: string): Promise<string[]> {
  const srcDir = path.join(repoRoot, "skills");
  const entries = (await fs.readdir(srcDir, { withFileTypes: true }))
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name)
    .filter((name) => name.startsWith("aind-") || name.startsWith("and-"));
  const out: string[] = [];
  for (const name of entries) {
    if (await isSkillDir(repoRoot, name)) out.push(name);
  }
  return out;
}

/** 读取 skill 目录 SKILL.md frontmatter 的 description（无则空串） */
async function readSkillDescription(skillDir: string): Promise<string> {
  try {
    const content = await fs.readFile(path.join(skillDir, "SKILL.md"), "utf8");
    const match = content.match(/^---\r?\n([\s\S]*?)\r?\n---/);
    if (!match) return "";
    const line = match[1].split(/\r?\n/).find((l) => /^description\s*:/.test(l));
    if (!line) return "";
    const raw = line.replace(/^description\s*:\s*/, "").trim();
    return raw.replace(/^"(.*)"$/, "$1").replace(/^'(.*)'$/, "$1");
  } catch {
    return "";
  }
}

/** 读取 skill 是否可分发：SKILL.md frontmatter 的 metadata.distribute（缺省 true） */
async function readSkillDistributable(skillDir: string): Promise<boolean> {
  try {
    const content = await fs.readFile(path.join(skillDir, "SKILL.md"), "utf8");
    const match = content.match(/^---\r?\n([\s\S]*?)\r?\n---/);
    if (!match) return true;
    const line = match[1].split(/\r?\n/).find((l) => /^\s+distribute\s*:/.test(l));
    if (!line) return true;
    const raw = line
      .replace(/^\s+distribute\s*:\s*/, "")
      .trim()
      .replace(/^"(.*)"$/, "$1")
      .replace(/^'(.*)'$/, "$1");
    return raw.toLowerCase() !== "false";
  } catch {
    return true;
  }
}

/** 源仓库 skills/ 下可分发的 aind-* skill */
async function listDistributableSkills(repoRoot: string): Promise<string[]> {
  const all = await listSourceSkills(repoRoot);
  const out: string[] = [];
  for (const id of all) {
    if (await readSkillDistributable(path.join(repoRoot, "skills", id))) out.push(id);
  }
  return out;
}

/** 目标期望 skill 集：源仓库 = 全部 aind-*；其他项目 = 仅可分发 aind-* */
export async function listExpectedSkillsFor(repoRoot: string, targetDir: string): Promise<string[]> {
  if (samePath(targetDir, repoRoot)) return listSourceSkills(repoRoot);
  return listDistributableSkills(repoRoot);
}

async function listExpectedSkills(opts: DeployOptions): Promise<string[]> {
  return listExpectedSkillsFor(opts.repoRoot, opts.targetDir);
}

// ---- 部署清单 ----

export interface DeployManifest {
  cliVersion?: string;
  schema?: number;
  agentsMdSha256?: string | null;
  /** 已装配的宿主 id 列表（旧版单宿主 manifest 缺该键，按 ["opencode"] 处理） */
  targets?: string[];
  faces?: {
    agentsMd?: boolean;
    commands?: string[];
    skills?: string[];
    declarations?: string[];
    machines?: boolean;
    [key: string]: unknown;
  };
  [key: string]: unknown;
}

export interface ReadManifestResult {
  manifest: DeployManifest | null;
  raw: string | null;
  warning?: string;
}

/** 读取部署清单；缺失 / 解析失败均按旧版安装处理（update 会重建） */
export async function readManifest(
  targetDir: string,
  target: string = "opencode",
): Promise<ReadManifestResult> {
  const targetPath = projectManifestPath(targetDir, target);
  const legacyPath = legacyManifestPath(targetDir, target);
  let raw: string;
  try {
    raw = await fs.readFile(targetPath, "utf8");
  } catch (err) {
    const code = (err as NodeJS.ErrnoException).code;
    if (code === "ENOENT") {
      try {
        raw = await fs.readFile(legacyPath, "utf8");
      } catch (legacyErr) {
        const legacyCode = (legacyErr as NodeJS.ErrnoException).code;
        if (legacyCode === "ENOENT") return { manifest: null, raw: null };
        return { manifest: null, raw: null, warning: `部署清单读取失败：${legacyPath}` };
      }
    } else {
      return { manifest: null, raw: null, warning: `部署清单读取失败：${targetPath}` };
    }
  }
  try {
    const parsed = JSON.parse(raw);
    if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
      throw new Error("manifest 不是对象");
    }
    return { manifest: parsed as DeployManifest, raw };
  } catch {
    return {
      manifest: null,
      raw,
      warning: `部署清单解析失败，按旧版安装处理：${targetPath}`,
    };
  }
}

interface ManifestContent {
  targetPath: string;
  content: string;
}

export interface TargetFaces {
  agentsMd?: boolean;
  commands?: string[];
  skills?: string[];
  declarations?: string[];
  machines?: boolean;
}

/** 读 manifest 的逐宿主面；旧版扁平结构按 opencode 单宿主迁移 */
export function manifestFaces(manifest: DeployManifest | null): Record<string, TargetFaces> {
  const raw = (manifest?.faces ?? null) as Record<string, unknown> | null;
  if (!raw) return {};
  if (Array.isArray(raw.commands) || Array.isArray(raw.skills) || typeof raw.agentsMd === "boolean") {
    return { opencode: raw as TargetFaces };
  }
  return raw as Record<string, TargetFaces>;
}

/** 已装宿主清单：manifest.targets > faces 键 > 旧版默认 opencode */
export function manifestTargetsOf(manifest: DeployManifest | null): string[] {
  const declared = Array.isArray(manifest?.targets)
    ? manifest!.targets!.filter((t): t is string => typeof t === "string")
    : [];
  if (declared.length > 0) return declared;
  const keys = Object.keys(manifestFaces(manifest));
  return keys.length > 0 ? keys : ["opencode"];
}

/**
 * 把部署清单的 `targets` 收敛为给定集合（`--prune-targets`）。
 * 只重写 `targets` 字段；`faces` / `agentsMdSha256` / `cliVersion` 原样保留。
 * 与现状相同则不写（幂等）；`keep` 为空时拒绝（无面可保留时不允许 prune）。
 */
export async function pruneManifestTargets(
  targetDir: string,
  keep: string[],
): Promise<{ changed: boolean; targetPath: string; targets: string[] }> {
  const keepIds = [...new Set(keep)].sort();
  if (keepIds.length === 0) {
    throw new Error("prune-targets 拒绝：目标项目没有任何现存声明面可保留（先 aind init）");
  }
  const read = await readManifest(targetDir);
  if (!read.raw) {
    throw new Error(`部署清单不存在：${projectManifestPath(targetDir)}（先 aind init）`);
  }
  const current = manifestTargetsOf(read.manifest).slice().sort();
  const changed = current.join(",") !== keepIds.join(",");
  const targetPath = projectManifestPath(targetDir);
  if (changed) {
    const doc = { ...(read.manifest as Record<string, unknown>), targets: keepIds };
    await fs.writeFile(targetPath, JSON.stringify(doc, null, 2) + "\n", "utf8");
  }
  return { changed, targetPath, targets: keepIds };
}

async function buildManifestContent(
  repoRoot: string,
  targetDir: string,
  agentsSha: string | null,
  target: string = "opencode",
): Promise<ManifestContent> {
  const profile = hostProfile(target);
  const skills = await listExpectedSkillsFor(repoRoot, targetDir).catch(() => [] as string[]);
  const existing = await readManifest(targetDir, target);
  const faces = { ...manifestFaces(existing.manifest) };
  const targets = new Set<string>(existing.raw ? manifestTargetsOf(existing.manifest) : []);
  targets.add(profile.id);
  faces[profile.id] = {
    agentsMd: true,
    commands: hasCommandsFace(profile) ? skills : [],
    skills: [...skills, "_shared"],
    declarations: ["aindops.yaml"],
    machines: true,
  };
  const manifest = {
    cliVersion: CLI_VERSION,
    schema: 1,
    agentsMdSha256: agentsSha,
    targets: [...targets],
    faces,
  };
  return {
    targetPath: projectManifestPath(targetDir, profile.id),
    content: JSON.stringify(manifest, null, 2) + "\n",
  };
}

// ---- update plan / apply ----

export interface CommandPlan {
  id: string;
  targetPath: string;
  content: string;
  changed: boolean;
}

export interface SkillFilePlan {
  relPath: string;
  sourcePath: string;
  targetPath: string;
  changed: boolean;
}

export interface SkillPlan {
  name: string;
  files: SkillFilePlan[];
  changed: boolean;
}

export interface StaleItem {
  kind: "command" | "skill" | "shared" | "file";
  label: string;
  fullPath: string;
}

export interface DeclarationPlan {
  action: "create" | "backfill" | "validate" | "skip";
  targetPath: string;
  content: string | null;
  keys: string[];
  /** 旧名声明面（andops.yaml，更名 AINDops 前的形态）；写入新名后移除 */
  legacyPath: string | null;
}

export interface MachinesPlan {
  action: "create" | "gitkeep" | "noop";
  targetPath: string;
}

export interface ManifestPlan {
  targetPath: string;
  content: string;
  changed: boolean;
}

export interface UpdatePlan {
  repoRoot: string;
  targetDir: string;
  isSourceRepo: boolean;
  /** 计划时 manifest 中已有的 agentsMdSha256 */
  manifestSha: string | null;
  /** 本计划针对的宿主 profile id */
  target: string;
  agents: AgentsClassification;
  commands: CommandPlan[];
  skills: SkillPlan[];
  stale: StaleItem[];
  declaration: DeclarationPlan;
  machines: MachinesPlan;
  manifest: ManifestPlan;
  normMigration: NormMigrationPlan;
  warnings: string[];
  blockers: string[];
}

export interface BuildUpdatePlanOptions {
  repoRoot: string;
  targetDir: string;
  forceAgents?: boolean;
  /** 目标宿主（profile id；缺省 opencode） */
  target?: string;
}

async function fileEqualsText(targetPath: string, content: string): Promise<boolean> {
  try {
    return (await fs.readFile(targetPath, "utf8")) === content;
  } catch {
    return false;
  }
}

async function fileEqualsBinary(sourcePath: string, targetPath: string): Promise<boolean> {
  try {
    const [source, target] = await Promise.all([fs.readFile(sourcePath), fs.readFile(targetPath)]);
    return source.equals(target);
  } catch {
    return false;
  }
}

async function planCommands(
  repoRoot: string,
  targetDir: string,
  expected: string[],
  target: string,
  warnings: string[],
): Promise<CommandPlan[]> {
  const profile = hostProfile(target);
  const dir = projectCommandsDir(targetDir, profile);
  if (!dir) return [];
  const templatePath = path.join(repoRoot, "cli", "templates", "command.md");
  let template: string;
  try {
    template = await fs.readFile(templatePath, "utf8");
  } catch {
    warnings.push("command 模板缺失（cli/templates/command.md），跳过 command 部署");
    return [];
  }
  const plans: CommandPlan[] = [];
  for (const id of expected) {
    const description = await readSkillDescription(path.join(repoRoot, "skills", id));
    const content = template
      .replaceAll("{{SKILL_ID}}", id)
      .replaceAll("{{DESCRIPTION}}", description);
    const targetPath = path.join(dir, `${id}.md`);
    plans.push({
      id,
      targetPath,
      content,
      changed: !(await fileEqualsText(targetPath, content)),
    });
  }
  return plans;
}

async function planSkills(
  repoRoot: string,
  targetDir: string,
  expected: string[],
  target: string,
  warnings: string[],
): Promise<SkillPlan[]> {
  const profile = hostProfile(target);
  const srcRoot = path.join(repoRoot, "skills");
  const names = [...expected];
  if (await pathExists(path.join(srcRoot, "_shared"))) names.push("_shared");

  const plans: SkillPlan[] = [];
  for (const name of names) {
    const srcDir = path.join(srcRoot, name);
    const dstDir = path.join(projectSkillsDir(targetDir, profile), name);
    let relFiles: string[];
    try {
      relFiles = [...(await listRelFiles(srcDir))].sort();
    } catch {
      warnings.push(`skills/${name} 不可读，跳过`);
      continue;
    }
    const files: SkillFilePlan[] = [];
    for (const rel of relFiles) {
      const sourcePath = path.join(srcDir, rel);
      const targetPath = path.join(dstDir, rel);
      files.push({
        relPath: rel,
        sourcePath,
        targetPath,
        changed: !(await fileEqualsBinary(sourcePath, targetPath)),
      });
    }
    plans.push({ name, files, changed: files.some((file) => file.changed) });
  }
  return plans;
}

async function planStale(
  repoRoot: string,
  targetDir: string,
  expected: string[],
  target: string,
): Promise<StaleItem[]> {
  const profile = hostProfile(target);
  const expectedSet = new Set(expected);
  const stale: StaleItem[] = [];

  // commands：目标 aind-*.md（旧 aind-*.md 迁移窗口），id 不在源清单（无命令面的宿主天然无 stale command）
  const commandsDir = projectCommandsDir(targetDir, profile);
  try {
    const files = (commandsDir ? await fs.readdir(commandsDir, { withFileTypes: true }) : [])
      .filter((entry) => entry.isFile() && (entry.name.startsWith("aind-") || entry.name.startsWith("and-")) && entry.name.endsWith(".md"))
      .map((entry) => entry.name);
    for (const name of files) {
      const id = commandIdFromFile(name);
      if (!expectedSet.has(id)) {
        stale.push({ kind: "command", label: `command ${name}`, fullPath: path.join(commandsDir!, name) });
      }
    }
  } catch {
    // 目录不存在
  }

  // skills：受管子树（aind-*/ 与旧 aind-*/ 与 _shared/）内递归比对
  const srcSkillsDir = path.join(repoRoot, "skills");
  const skillsDir = projectSkillsDir(targetDir, profile);
  try {
    const skillDirs = (await fs.readdir(skillsDir, { withFileTypes: true }))
      .filter((entry) => entry.isDirectory())
      .map((entry) => entry.name);
    for (const name of skillDirs) {
      const managed = name.startsWith("aind-") || name.startsWith("and-") || name === "_shared";
      if (!managed) continue;
      const dstSub = path.join(skillsDir, name);
      const srcSub = path.join(srcSkillsDir, name);
      const inExpected = name === "_shared" ? await pathExists(srcSub) : expectedSet.has(name);
      if (!inExpected || !(await pathExists(srcSub))) {
        stale.push({
          kind: name === "_shared" ? "shared" : "skill",
          label: name === "_shared" ? "共享模块 _shared/" : `skill ${name}/`,
          fullPath: dstSub,
        });
        continue;
      }
      const sourceFiles = await listRelFiles(srcSub);
      const targetFiles = await listRelFiles(dstSub);
      for (const rel of targetFiles) {
        if (!sourceFiles.has(rel)) {
          stale.push({ kind: "file", label: `${name}/${rel}`, fullPath: path.join(dstSub, rel) });
        }
      }
    }
  } catch {
    // 目录不存在
  }

  return stale;
}

/** 声明面待校验键：点路径 + 行式判据 + 可补齐判据 + 补齐片段 */
interface DeclKey {
  path: string;
  present: (text: string) => boolean;
  canBackfill: (text: string) => boolean;
  snippet: string;
}

const DECL_KEYS: DeclKey[] = [
  {
    path: "skills.aind-env-tidy.idle_days",
    present: (text) => /(^|\n)[^\S\n]*idle_days\s*:/.test(text),
    canBackfill: (text) => !/(^|\n)skills\s*:/.test(text),
    snippet: "skills:\n  aind-env-tidy:\n    idle_days: 2\n",
  },
];

async function planDeclaration(
  repoRoot: string,
  targetDir: string,
  target: string,
  warnings: string[],
): Promise<DeclarationPlan> {
  const profile = hostProfile(target);
  const targetPath = projectDeclPath(targetDir, profile);
  // 旧名声明面（产品更名 AINDops 前）：兼容读一版，写入一律新名
  const legacyPath = path.join(targetDir, profile.hostDir, "andops.yaml");
  let existingPath: string = targetPath;
  if (!(await pathExists(targetPath)) && (await pathExists(legacyPath))) {
    existingPath = legacyPath;
    warnings.push("声明面 andops.yaml 已更名 aindops.yaml（本版兼容读取；写入一律新名）");
  }
  if (!(await pathExists(existingPath))) {
    const templatePath = path.join(repoRoot, "cli", "templates", "aindops.yaml.template");
    try {
      const content = await fs.readFile(templatePath, "utf8");
      return { action: "create", targetPath, content, keys: [], legacyPath: null };
    } catch {
      warnings.push("声明面模板缺失（cli/templates/aindops.yaml.template），跳过生成");
      return { action: "skip", targetPath, content: null, keys: [], legacyPath: null };
    }
  }

  let text: string;
  try {
    text = await fs.readFile(existingPath, "utf8");
  } catch {
    warnings.push("声明面读取失败，跳过校验");
    return { action: "skip", targetPath, content: null, keys: [], legacyPath: null };
  }

  const keys: string[] = [];
  let next = text;
  for (const key of DECL_KEYS) {
    if (key.present(next)) continue;
    if (!key.canBackfill(next)) {
      warnings.push(`声明面空头键 ${key.path}（已有 skills 段，未自动补，请人工确认）`);
      continue;
    }
    next = next.replace(/\s*$/, "\n") + key.snippet;
    keys.push(key.path);
  }

  if (keys.length === 0) {
    return { action: "validate", targetPath, content: null, keys: [], legacyPath: null };
  }
  return {
    action: "backfill",
    targetPath,
    content: next,
    keys,
    legacyPath: existingPath === legacyPath ? legacyPath : null,
  };
}

async function planMachines(
  targetDir: string,
  target: string,
  warnings: string[],
): Promise<MachinesPlan> {
  const profile = hostProfile(target);
  const targetPath = projectMachinesDir(targetDir, profile);
  if (!(await pathExists(targetPath))) return { action: "create", targetPath };
  try {
    const entries = await fs.readdir(targetPath);
    return { action: entries.length === 0 ? "gitkeep" : "noop", targetPath };
  } catch {
    warnings.push("机器配置面存在但不可读，跳过");
    return { action: "noop", targetPath };
  }
}

/** 构建只读 update 计划：不写目标项目、不写 manifest、不写登记表 */
export async function buildUpdatePlan(options: BuildUpdatePlanOptions): Promise<UpdatePlan> {
  const warnings: string[] = [];
  const blockers: string[] = [];
  const isSourceRepo = samePath(options.targetDir, options.repoRoot);
  const target = hostProfile(options.target ?? "opencode").id;

  const read = await readManifest(options.targetDir, target);
  if (read.warning) warnings.push(read.warning);
  const manifestSha =
    typeof read.manifest?.agentsMdSha256 === "string" ? read.manifest.agentsMdSha256 : null;

  const agents = await classifyAgents({
    repoRoot: options.repoRoot,
    targetDir: options.targetDir,
    manifestSha,
    force: options.forceAgents,
  });

  let expected: string[] = [];
  try {
    expected = await listExpectedSkillsFor(options.repoRoot, options.targetDir);
  } catch {
    warnings.push("仓库 skills/ 目录不可访问，command / skills 计划为空");
  }

  const commands = await planCommands(options.repoRoot, options.targetDir, expected, target, warnings);
  const skills = await planSkills(options.repoRoot, options.targetDir, expected, target, warnings);
  const stale = await planStale(options.repoRoot, options.targetDir, expected, target);
  const declaration = await planDeclaration(options.repoRoot, options.targetDir, target, warnings);
  const machines = await planMachines(options.targetDir, target, warnings);
  const normMigration = await planNormMigration(options.repoRoot, options.targetDir);

  const manifest = await buildManifestContent(options.repoRoot, options.targetDir, agents.sha, target);
  const manifestChanged = read.raw !== manifest.content;

  return {
    repoRoot: options.repoRoot,
    targetDir: options.targetDir,
    isSourceRepo,
    target,
    manifestSha,
    agents,
    commands,
    skills,
    stale,
    declaration,
    machines,
    manifest: { ...manifest, changed: manifestChanged },
    normMigration,
    warnings,
    blockers,
  };
}

export function hasFaceWrites(plan: UpdatePlan): boolean {
  return (
    plan.agents.action === "create" ||
    plan.agents.action === "refresh" ||
    plan.commands.some((command) => command.changed) ||
    plan.skills.some((skill) => skill.changed) ||
    plan.stale.length > 0 ||
    plan.declaration.action === "create" ||
    plan.declaration.action === "backfill" ||
    plan.machines.action === "create" ||
    plan.machines.action === "gitkeep" ||
    plan.normMigration.items.some((item) => item.action === "move" || item.action === "delete")
  );
}

export function hasAnyWrites(plan: UpdatePlan): boolean {
  return hasFaceWrites(plan) || plan.manifest.changed;
}

export type PlanStatus = "updated" | "unchanged" | "blocked" | "partial";

/** 按计划预测执行结果（blocked 只在 AGENTS 无法刷新且有其他面可写时为 partial） */
export function planStatus(plan: UpdatePlan): PlanStatus {
  if (plan.blockers.length > 0) return "blocked";
  if (plan.agents.action === "blocked") return hasFaceWrites(plan) ? "partial" : "blocked";
  return hasAnyWrites(plan) ? "updated" : "unchanged";
}

export interface ApplyUpdateOptions {
  forceAgents?: boolean;
  forceNorms?: boolean;
}

export interface ApplyResult {
  status: "updated" | "unchanged" | "partial" | "blocked";
  actions: string[];
  warnings: string[];
  agentsSha: string | null;
  agentsBlocked: boolean;
}

/** 执行 update 计划；写前复核 AGENTS 哈希，plan 后被用户修改则降级 blocked */
export async function applyUpdate(
  plan: UpdatePlan,
  options: ApplyUpdateOptions = {},
): Promise<ApplyResult> {
  const actions: string[] = [];
  const warnings = [...plan.warnings];
  if (plan.blockers.length > 0) {
    return {
      status: "blocked",
      actions,
      warnings: [...warnings, ...plan.blockers],
      agentsSha: plan.agents.sha,
      agentsBlocked: true,
    };
  }

  let agentsSha = plan.agents.sha;
  let agentsBlocked = plan.agents.action === "blocked";
  let faceWrites = false;

  if (plan.agents.action === "skip") {
    actions.push("AGENTS.md：源仓库跳过");
    agentsSha = null;
  } else if (plan.agents.action === "create" || plan.agents.action === "refresh") {
    // 写前复核：计划生成后用户可能又改过 AGENTS.md
    const recheck = await classifyAgents({
      repoRoot: plan.repoRoot,
      targetDir: plan.targetDir,
      manifestSha: plan.manifestSha,
      force: options.forceAgents,
    });
    if (recheck.action === "create" || recheck.action === "refresh") {
      await fs.mkdir(path.dirname(recheck.targetPath), { recursive: true });
      await fs.writeFile(recheck.targetPath, recheck.content ?? "", "utf8");
      actions.push(`AGENTS.md：${recheck.action === "create" ? "创建" : "刷新"}`);
      agentsSha = recheck.sha;
      agentsBlocked = false;
      faceWrites = true;
    } else if (recheck.action === "noop") {
      agentsSha = recheck.sha;
      agentsBlocked = false;
    } else {
      agentsBlocked = true;
      agentsSha = plan.manifestSha;
      warnings.push("AGENTS.md 在计划后发生变化，已降级为 blocked，未覆盖");
    }
  } else if (plan.agents.action === "blocked") {
    warnings.push("AGENTS.md 被修改或含自定义内容，未覆盖（可加 --force-agents）");
  }

  for (const command of plan.commands) {
    if (!command.changed) continue;
    await fs.mkdir(path.dirname(command.targetPath), { recursive: true });
    await fs.writeFile(command.targetPath, command.content, "utf8");
    actions.push(`command：${path.basename(command.targetPath)}`);
    faceWrites = true;
  }

  for (const skill of plan.skills) {
    for (const file of skill.files) {
      if (!file.changed) continue;
      await fs.mkdir(path.dirname(file.targetPath), { recursive: true });
      await fs.copyFile(file.sourcePath, file.targetPath);
      actions.push(`skills：${skill.name}/${file.relPath}`);
      faceWrites = true;
    }
  }

  if (
    (plan.declaration.action === "create" || plan.declaration.action === "backfill") &&
    plan.declaration.content !== null
  ) {
    await fs.mkdir(path.dirname(plan.declaration.targetPath), { recursive: true });
    await fs.writeFile(plan.declaration.targetPath, plan.declaration.content, "utf8");
    actions.push(
      plan.declaration.action === "create"
        ? "声明面：已生成"
        : `声明面：已补齐 ${plan.declaration.keys.join("、")}`,
    );
    // 旧名声明面迁移：新名写入成功后移除旧文件，避免声明面分裂
    if (plan.declaration.legacyPath && (await pathExists(plan.declaration.legacyPath))) {
      await fs.rm(plan.declaration.legacyPath, { force: true });
      actions.push("声明面：旧 andops.yaml 已移除（更名 aindops.yaml）");
    }
    faceWrites = true;
  }

  if (plan.machines.action === "create" || plan.machines.action === "gitkeep") {
    await fs.mkdir(plan.machines.targetPath, { recursive: true });
    await fs.writeFile(path.join(plan.machines.targetPath, ".gitkeep"), "", "utf8");
    actions.push(
      plan.machines.action === "create" ? "机器配置面：已创建" : "机器配置面：已补占位",
    );
    faceWrites = true;
  }

  for (const item of plan.stale) {
    if (await pathExists(item.fullPath)) {
      await fs.rm(item.fullPath, { recursive: true, force: true });
      actions.push(`prune：已清理 ${item.label}`);
      faceWrites = true;
    }
  }
  for (const skill of plan.skills) {
    await removeEmptyDirs(path.join(projectSkillsDir(plan.targetDir, hostProfile(plan.target)), skill.name));
  }

  const migration = await applyNormMigration(plan.targetDir, plan.normMigration);
  actions.push(...migration);
  if (migration.length > 0) faceWrites = true;
  if (options.forceNorms) {
    warnings.push("--force-norms 已退役：团队层改走单源指针，本次忽略");
  }

  // 清单落点与逐宿主面在计划期已定；此处只回填最终的 AGENTS 哈希，避免 apply 中途声明面生成导致落点漂移
  const manifestDoc = JSON.parse(plan.manifest.content) as Record<string, unknown>;
  manifestDoc.agentsMdSha256 = agentsSha;
  const manifest = {
    targetPath: plan.manifest.targetPath,
    content: JSON.stringify(manifestDoc, null, 2) + "\n",
  };
  const existingManifest = await fs.readFile(manifest.targetPath, "utf8").catch(() => null);
  let manifestWritten = false;
  if (existingManifest !== manifest.content) {
    await fs.mkdir(path.dirname(manifest.targetPath), { recursive: true });
    await fs.writeFile(manifest.targetPath, manifest.content, "utf8");
    actions.push("部署清单：更新");
    manifestWritten = true;
  }

  const status = agentsBlocked
    ? faceWrites
      ? "partial"
      : "blocked"
    : faceWrites || manifestWritten
      ? "updated"
      : "unchanged";

  return { status, actions, warnings, agentsSha, agentsBlocked };
}

// ---- init 首次安装（保持逐步骤确认语义） ----

export interface InitOptions {
  repoRoot: string;
  targetDir: string;
  yes: boolean;
  /** 目标宿主（profile id；缺省 opencode） */
  target?: string;
  /** 覆盖已改的默认值层规范（--force-norms） */
  forceNorms?: boolean;
}

export interface InitResult {
  results: string[];
  agentsSha: string | null;
}

/** 部署 command（init 使用；update 走 plan/apply）；无命令面的宿主直接跳过 */
export async function deployCommands(opts: DeployOptions): Promise<string[]> {
  const profile = hostProfile(opts.target ?? "opencode");
  const dir = projectCommandsDir(opts.targetDir, profile);
  if (!dir) return [];
  const templatePath = path.join(opts.repoRoot, "cli", "templates", "command.md");
  let template: string;
  try {
    template = await fs.readFile(templatePath, "utf8");
  } catch {
    return ["command：模板缺失（cli/templates/command.md），跳过"];
  }
  let skillIds: string[];
  try {
    skillIds = await listExpectedSkills(opts);
  } catch {
    return ["command：仓库 skills/ 目录不可访问，跳过"];
  }
  await fs.mkdir(dir, { recursive: true });
  const results: string[] = [];
  for (const id of skillIds) {
    const description = await readSkillDescription(path.join(opts.repoRoot, "skills", id));
    const content = template
      .replaceAll("{{SKILL_ID}}", id)
      .replaceAll("{{DESCRIPTION}}", description);
    const dst = path.join(dir, `${id}.md`);
    await fs.writeFile(dst, content, "utf8");
    results.push(`command：${id}.md 已部署到 ${dst}`);
  }
  return results;
}

/** 拷贝 skills 副本（init 使用；update 走 plan/apply） */
export async function copySkills(opts: DeployOptions): Promise<string[]> {
  const srcDir = path.join(opts.repoRoot, "skills");
  const dstDir = projectSkillsDir(opts.targetDir, hostProfile(opts.target ?? "opencode"));
  let expected: string[];
  try {
    expected = await listExpectedSkills(opts);
  } catch {
    return ["skills：仓库 skills/ 目录不可访问，跳过"];
  }
  const targets = [...expected];
  if (await pathExists(path.join(srcDir, "_shared"))) targets.push("_shared");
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

/** 项目声明面：不存在则 scaffold；存在则仅键校验（空头键补齐，不覆盖项目值） */
export async function deployDeclaration(opts: DeployOptions): Promise<string[]> {
  const dst = projectDeclPath(opts.targetDir, hostProfile(opts.target ?? "opencode"));
  if (!(await pathExists(dst))) {
    const tmplPath = path.join(opts.repoRoot, "cli", "templates", "aindops.yaml.template");
    let content: string;
    try {
      content = await fs.readFile(tmplPath, "utf8");
    } catch {
      return ["声明面：模板缺失（cli/templates/aindops.yaml.template），跳过生成"];
    }
    const ok = await confirm(`将生成项目声明面 ${dst}，确认？`, opts.yes);
    if (!ok) return ["声明面：未确认，跳过生成"];
    await fs.mkdir(path.dirname(dst), { recursive: true });
    await fs.writeFile(dst, content, "utf8");
    return [`声明面：已生成 ${dst}`];
  }
  let text: string;
  try {
    text = await fs.readFile(dst, "utf8");
  } catch {
    return ["声明面：读取失败，跳过校验"];
  }
  const results: string[] = [];
  for (const key of DECL_KEYS) {
    if (key.present(text)) continue;
    if (!key.canBackfill(text)) {
      results.push(`声明面：空头键 ${key.path}（已有 skills 段，未自动补，请人工确认）`);
      continue;
    }
    const ok = await confirm(`声明面缺键 ${key.path}（空头键），补齐？`, opts.yes);
    if (!ok) {
      results.push(`声明面：空头键 ${key.path} 未确认补齐`);
      continue;
    }
    text = text.replace(/\s*$/, "\n") + key.snippet;
    await fs.writeFile(dst, text, "utf8");
    results.push(`声明面：已补齐空头键 ${key.path}`);
  }
  if (results.length === 0) results.push("声明面：存在且键齐全（不覆盖项目值）");
  return results;
}

/** 机器配置声明面：不存在则创建；存在且为空则补 `.gitkeep` */
export async function deployMachinesFace(opts: DeployOptions): Promise<string[]> {
  const dst = projectMachinesDir(opts.targetDir, hostProfile(opts.target ?? "opencode"));
  const keep = path.join(dst, ".gitkeep");
  if (await pathExists(dst)) {
    let entries: string[];
    try {
      entries = await fs.readdir(dst);
    } catch {
      return ["机器配置面：存在但不可读，跳过"];
    }
    if (entries.length > 0) return ["机器配置面：已存在（不覆盖项目机器配置）"];
    const ok = await confirm(`机器配置面 ${dst} 为空，补 .gitkeep 占位？`, opts.yes);
    if (!ok) return ["机器配置面：空面补占位未确认"];
    await fs.writeFile(keep, "", "utf8");
    return [`机器配置面：已补占位 ${keep}`];
  }
  const ok = await confirm(`将创建机器配置面 ${dst}（机器供给声明面），确认？`, opts.yes);
  if (!ok) return ["机器配置面：未确认，跳过创建"];
  await fs.mkdir(dst, { recursive: true });
  await fs.writeFile(keep, "", "utf8");
  return [`机器配置面：已创建 ${dst}`];
}

/** init 的部署清单：写入受管 AGENTS 哈希（源仓库 / 未生成时为 null） */
async function deployManifestWithHash(opts: DeployOptions, agentsSha: string | null): Promise<string[]> {
  const manifest = await buildManifestContent(
    opts.repoRoot,
    opts.targetDir,
    agentsSha,
    opts.target ?? "opencode",
  );
  await fs.mkdir(path.dirname(manifest.targetPath), { recursive: true });
  await fs.writeFile(manifest.targetPath, manifest.content, "utf8");
  return [`部署清单：已写入 ${manifest.targetPath}`];
}

/** 项目层规范目录（随项目走）：init 脚手架；update 不写其中内容 */
export const PROJECT_NORM_DIR = path.join("norms", "project");

/** 旧版团队层副本目录（3.x 起退役，由 update 一次性迁移到项目层或删除） */
const LEGACY_NORM_DIRS = [path.join("norms", "business"), path.join("norms", "defaults")];

export type NormMigrationAction = "move" | "delete" | "keep";

export interface NormMigrationItem {
  action: NormMigrationAction;
  from: string;
  to: string | null;
  reason: string;
}

export interface NormMigrationPlan {
  items: NormMigrationItem[];
}

/** 旧副本名 → 团队层种子名（语言默认由 `code-<lang>.md` 统一为 `AGENTS-code-<lang>.md`） */
function teamSeedName(name: string): string {
  const m = /^code-([a-z-]+)\.md$/.exec(name);
  return m ? `AGENTS-code-${m[1]}.md` : name;
}

async function readTeamSeed(repoRoot: string, name: string): Promise<string | null> {
  const seed = path.join(repoRoot, "cli", "templates", "norms", "team", teamSeedName(name));
  try {
    return await fs.readFile(seed, "utf8");
  } catch {
    return null;
  }
}

/** 存量副本迁移计划（只读）：已改 → 项目层；未改 → 删除；判不了 → 保留 */
export async function planNormMigration(
  repoRoot: string,
  targetDir: string,
): Promise<NormMigrationPlan> {
  const items: NormMigrationItem[] = [];
  for (const dir of LEGACY_NORM_DIRS) {
    const srcDir = path.join(targetDir, dir);
    if (!(await pathExists(srcDir))) continue;
    const ledgerPath = path.join(srcDir, ".andops-norms.json");
    let ledger: Record<string, string> = {};
    if (await pathExists(ledgerPath)) {
      try {
        ledger = JSON.parse(await fs.readFile(ledgerPath, "utf8")) as Record<string, string>;
        items.push({
          action: "delete",
          from: ledgerPath,
          to: null,
          reason: "哈希基线随复制机制退役",
        });
      } catch {
        items.push({
          action: "keep",
          from: ledgerPath,
          to: null,
          reason: "基线不可解析，保留待人工确认",
        });
      }
    }
    let entries: string[] = [];
    try {
      entries = await fs.readdir(srcDir);
    } catch {
      items.push({ action: "keep", from: srcDir, to: null, reason: "目录不可读，保留待人工确认" });
      continue;
    }
    for (const name of entries) {
      if (!name.endsWith(".md")) continue;
      const from = path.join(srcDir, name);
      const current = sha256(await fs.readFile(from, "utf8"));
      const baseline = ledger[name] ?? null;
      const seed = await readTeamSeed(repoRoot, name);
      const untouched =
        baseline !== null ? baseline === current : seed !== null ? sha256(seed) === current : false;
      if (name === "README.md") {
        items.push({ action: "delete", from, to: null, reason: "目录说明随复制机制退役" });
        continue;
      }
      if (untouched) {
        items.push({
          action: "delete",
          from,
          to: null,
          reason: "未改动副本（团队层改走单源指针）",
        });
        continue;
      }
      const to = path.join(targetDir, PROJECT_NORM_DIR, name);
      if (await pathExists(to)) {
        items.push({ action: "keep", from, to, reason: "项目层已有同名文件，未覆盖" });
      } else {
        items.push({ action: "move", from, to, reason: "已改动副本 → 项目特例" });
      }
    }
  }
  return { items };
}

/** 执行迁移计划（幂等；只移动 / 删除，不改内容） */
export async function applyNormMigration(
  targetDir: string,
  plan: NormMigrationPlan,
): Promise<string[]> {
  const actions: string[] = [];
  for (const item of plan.items) {
    if (item.action === "delete") {
      if (!(await pathExists(item.from))) continue;
      await fs.rm(item.from, { recursive: false, force: true });
      actions.push(`规范副本：删除 ${item.from}`);
    } else if (item.action === "move" && item.to) {
      if (!(await pathExists(item.from))) continue;
      await fs.mkdir(path.dirname(item.to), { recursive: true });
      await fs.rename(item.from, item.to);
      actions.push(`规范副本：迁移 ${item.from} → ${item.to}（项目特例）`);
    }
  }
  for (const dir of LEGACY_NORM_DIRS) {
    await removeEmptyDirs(path.join(targetDir, dir));
  }
  return actions;
}

/** init 脚手架项目层规范目录（空目录 + 说明；[禁止] 写项目正文） */
export async function deployProjectNormDir(opts: DeployOptions): Promise<string[]> {
  const dst = path.join(opts.targetDir, PROJECT_NORM_DIR);
  if (await pathExists(dst)) {
    return [`项目层规范目录：已存在（不覆盖）${dst}`];
  }
  await fs.mkdir(dst, { recursive: true });
  const readme = [
    "# 项目特例（project）",
    "",
    "- 本目录只放**本项目对团队约定的偏离与自定**（项目特例）；团队层正文在 AINDops 仓，经项目根 `AGENTS.md` 指针读取。",
    "- `aind update` 不写本目录任何文件；新增 / 修改请人工维护。",
    "- 与团队约定冲突时以本目录为准，但 [必须] 在此显式声明（[禁止] 改写团队正文）。",
    "",
  ].join("\n");
  await fs.writeFile(path.join(dst, "README.md"), readme, "utf8");
  return [`项目层规范目录：已创建 ${dst}`];
}

/** init 主流程：AGENTS（严格中断）→ command → skills → 声明面 → 机器面 → 默认值层规范 → manifest */
export async function deployInit(opts: InitOptions): Promise<InitResult> {
  const deployOpts: DeployOptions = { ...opts, mode: "init", target: opts.target ?? "opencode" };
  const results: string[] = [];
  let agentsSha: string | null = null;

  if (samePath(opts.targetDir, opts.repoRoot)) {
    results.push("AGENTS.md：源仓库跳过（目标即 AINDops 源仓库，已有权威路由表）");
  } else {
    if (await agentsFileExists(opts.targetDir)) {
      const targetPath = path.join(opts.targetDir, "AGENTS.md");
      throw new Error(
        `目标 ${targetPath} 已存在 AGENTS.md，请人工先处理（本 CLI 不自动覆盖）；处理后可重试`,
      );
    }
    const content = await renderAgentsTemplate(opts.repoRoot, opts.targetDir);
    const targetPath = path.join(opts.targetDir, "AGENTS.md");
    const ok = await confirm(`将在 ${targetPath} 生成 AINDops 指针，确认？`, opts.yes);
    if (!ok) {
      results.push("AGENTS.md：未确认，跳过生成");
    } else {
      await fs.mkdir(opts.targetDir, { recursive: true });
      await fs.writeFile(targetPath, content, "utf8");
      agentsSha = sha256(content);
      results.push(
        `AGENTS.md：已生成指针 ${targetPath}（指向 ${path.resolve(opts.repoRoot).replace(/\\/g, "/")}/AGENTS.md）`,
      );
    }
  }

  results.push(...(await deployCommands(deployOpts)));
  results.push(...(await copySkills(deployOpts)));
  results.push(...(await deployDeclaration(deployOpts)));
  results.push(...(await deployMachinesFace(deployOpts)));
  results.push(...(await deployProjectNormDir(deployOpts)));
  results.push(...(await deployManifestWithHash(deployOpts, agentsSha)));
  return { results, agentsSha };
}

// ---- target 校验（宿主 profile 表是唯一权威） ----

export { SUPPORTED_TARGETS };

export function assertTarget(target: string): void {
  hostProfile(target);
}
