// opencode 目标适配器：AGENTS.md 指针、command 部署、skills 拷贝（部署到目标项目 .opencode/）
import { promises as fs } from "node:fs";
import type { Dirent } from "node:fs";
import * as path from "node:path";
import { createInterface } from "node:readline";

export interface DeployOptions {
  /** AndOps 仓库根目录 */
  repoRoot: string;
  /** 目标项目目录 */
  targetDir: string;
  /** 是否跳过确认（非交互） */
  yes: boolean;
  /** 部署模式：init（全新接入）或 update（同步刷新） */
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

/** 目标项目 .opencode/machines 目录（机器配置标准声明面） */
function projectMachinesDir(targetDir: string): string {
  return path.join(projectOpendir(targetDir), "machines");
}

/** 目标项目 .opencode/andops.yaml（项目声明面） */
function projectDeclPath(targetDir: string): string {
  return path.join(projectOpendir(targetDir), "andops.yaml");
}

/** 目标项目 .opencode/.andops-manifest.json（部署清单） */
function projectManifestPath(targetDir: string): string {
  return path.join(projectOpendir(targetDir), ".andops-manifest.json");
}

/** CLI 版本（写入部署清单） */
export const CLI_VERSION = "0.1.0";

async function pathExists(p: string): Promise<boolean> {
  return fs
    .access(p)
    .then(() => true)
    .catch(() => false);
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

/** 是否 AndOps 源仓库：目标目录 == 仓库根 */
function isSourceRepo(targetDir: string, repoRoot: string): boolean {
  return path.resolve(targetDir) === path.resolve(repoRoot);
}

// ---- skill 清单（单一权威：AndOps 仓库 skills/ 目录） ----

/** skill 存在判据：`skills/<name>/` 目录且含 `SKILL.md`。
 *
 * 仅「目录 + `and-` 前缀」不足以判定 skill——改名 / 退役后可能残留只含被忽略产物
 * （如 `__pycache__/`）的空壳目录，`git mv` 删不掉被忽略文件。缺 `SKILL.md` 的目录
 * SHALL NOT 视为 skill（注册清单 / command / 副本 / 反向清理的单一基准）。
 * `_shared` 无 `SKILL.md`，不经此处（走各调用点的独立分支）。
 */
async function isSkillDir(repoRoot: string, name: string): Promise<boolean> {
  return pathExists(path.join(repoRoot, "skills", name, "SKILL.md"));
}

/** 源仓库 skills/ 目录下的 and-* skill 目录名清单（含 `SKILL.md` 者为 skill；command 生成与反向清理的单一基准） */
async function listSourceSkills(repoRoot: string): Promise<string[]> {
  const srcDir = path.join(repoRoot, "skills");
  const entries = (await fs.readdir(srcDir, { withFileTypes: true }))
    .filter((e) => e.isDirectory())
    .map((e) => e.name)
    .filter((n) => n.startsWith("and-"));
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
    const fm = match[1];
    const line = fm.split(/\r?\n/).find((l) => /^description\s*:/.test(l));
    if (!line) return "";
    const raw = line.replace(/^description\s*:\s*/, "").trim();
    return raw.replace(/^"(.*)"$/, "$1").replace(/^'(.*)'$/, "$1");
  } catch {
    return "";
  }
}

/**
 * 读取 skill 是否**可分发**：SKILL.md frontmatter 的 `metadata.distribute`。
 * 缺省 true（可分发）；显式 `distribute: false`（metadata 下的缩进键）= 仅本仓。
 */
async function readSkillDistributable(skillDir: string): Promise<boolean> {
  try {
    const content = await fs.readFile(path.join(skillDir, "SKILL.md"), "utf8");
    const match = content.match(/^---\r?\n([\s\S]*?)\r?\n---/);
    if (!match) return true;
    // 仅匹配带缩进的 distribute 行（metadata 子键），避免误判顶层键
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

/** 源仓库 skills/ 下【可分发】的 and-* skill（剔除 `metadata.distribute:false` 的仅本仓 skill） */
async function listDistributableSkills(repoRoot: string): Promise<string[]> {
  const all = await listSourceSkills(repoRoot);
  const out: string[] = [];
  for (const id of all) {
    if (await readSkillDistributable(path.join(repoRoot, "skills", id))) out.push(id);
  }
  return out;
}

/** 目标期望 skill 集：**源仓库** = 全部 and-*（含仅本仓，源仓库内照常安装）；**其他项目** = 仅可分发 and-* */
async function listExpectedSkills(opts: DeployOptions): Promise<string[]> {
  if (isSourceRepo(opts.targetDir, opts.repoRoot)) {
    return listSourceSkills(opts.repoRoot);
  }
  return listDistributableSkills(opts.repoRoot);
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
  let skillIds: string[];
  try {
    skillIds = await listExpectedSkills(opts);
  } catch {
    return ["command：仓库 skills/ 目录不可访问，跳过"];
  }
  const dir = projectCommandsDir(opts.targetDir);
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

// ---- skills 拷贝部署（目标项目 .opencode/skills/） ----

export async function copySkills(opts: DeployOptions): Promise<string[]> {
  const srcDir = path.join(opts.repoRoot, "skills");
  const dstDir = projectSkillsDir(opts.targetDir);
  let expected: string[];
  try {
    expected = await listExpectedSkills(opts);
  } catch {
    return ["skills：仓库 skills/ 目录不可访问，跳过"];
  }
  // 拷贝期望集 and-* 目录与共享模块 _shared/（非源仓库不含仅本仓 skill）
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

// ---- update 反向清理（prune：仅 and- 命名空间） ----

/** update 反向清理：删除目标侧已退役的 and-* command/skill（仅 and- 前缀与 _shared 跟随，其余一律跳过） */
async function pruneStale(opts: DeployOptions): Promise<string[]> {
  if (opts.mode !== "update") return [];
  let expected: string[];
  try {
    expected = await listExpectedSkills(opts);
  } catch {
    return ["prune：仓库 skills/ 目录不可访问，跳过"];
  }
  const sourceSet = new Set(expected);

  // 先收集待删项，再统一确认与删除（避免半途状态）
  interface StaleItem {
    kind: "command" | "skill" | "shared" | "file";
    label: string;
    fullPath: string;
  }
  const stale: StaleItem[] = [];

  // commands：目标 and-*.md，id 不在源清单
  const cmdsDir = projectCommandsDir(opts.targetDir);
  try {
    const cmdFiles = (await fs.readdir(cmdsDir, { withFileTypes: true }))
      .filter((e) => e.isFile() && e.name.startsWith("and-") && e.name.endsWith(".md"))
      .map((e) => e.name);
    for (const name of cmdFiles) {
      const id = name.slice(0, -3);
      if (!sourceSet.has(id)) {
        stale.push({ kind: "command", label: `command ${name}`, fullPath: path.join(cmdsDir, name) });
      }
    }
  } catch {
    // commands 目录不存在则无可清理
  }

  // skills：受管子树（and-*/ 与 _shared/）内递归比对，目标侧独有的文件即 stale；
  // 源侧不存在该顶层名则整棵子树 stale。命名空间外的兄弟目录（openspec-*/用户自建）一律不碰。
  const srcSkillsDir = path.join(opts.repoRoot, "skills");
  const skillsDir = projectSkillsDir(opts.targetDir);
  const managedSubtrees: Array<{ dst: string }> = [];
  try {
    const skillDirs = (await fs.readdir(skillsDir, { withFileTypes: true }))
      .filter((e) => e.isDirectory())
      .map((e) => e.name);
    for (const name of skillDirs) {
      const managed = name.startsWith("and-") || name === "_shared";
      if (!managed) continue; // 命名空间外不碰
      const dstSub = path.join(skillsDir, name);
      const srcSub = path.join(srcSkillsDir, name);
      // 期望面判定：_shared 看源侧是否存在；and-* 看是否在期望集（非源仓库剔除仅本仓 skill）
      const inExpected = name === "_shared" ? await pathExists(srcSub) : sourceSet.has(name);
      if (!inExpected || !(await pathExists(srcSub))) {
        // 源侧无该顶层名 / 不在期望面（如非源仓库中的仅本仓 skill）→ 整棵子树 stale
        const label = name === "_shared" ? "共享模块 _shared/" : `skill ${name}/`;
        stale.push({ kind: name === "_shared" ? "shared" : "skill", label, fullPath: dstSub });
        continue;
      }
      managedSubtrees.push({ dst: dstSub });
      const srcFiles = await listRelFiles(srcSub);
      const dstFiles = await listRelFiles(dstSub);
      for (const rel of dstFiles) {
        if (!srcFiles.has(rel)) {
          stale.push({ kind: "file", label: `${name}/${rel}`, fullPath: path.join(dstSub, rel) });
        }
      }
    }
  } catch {
    // skills 目录不存在则无可清理
  }

  if (stale.length === 0) {
    return ["prune：无已退役 and-* 项"];
  }

  // 确认门禁：无 --yes 时列出将删项请求确认，未确认不删
  const list = stale.map((s) => s.label).join("、");
  const ok = await confirm(`发现 ${stale.length} 个已退役 and-* 项（${list}），删除？`, opts.yes);
  if (!ok) return [`prune：未确认，跳过清理 ${stale.length} 项`];

  const results: string[] = [];
  for (const item of stale) {
    await fs.rm(item.fullPath, { recursive: true, force: true });
    results.push(`prune：已清理 ${item.label}`);
  }
  // 删除文件后回收受管子树内的空壳目录
  for (const sub of managedSubtrees) {
    await removeEmptyDirs(sub.dst);
  }
  return results;
}

// ---- 项目声明面投递 + 部署清单（init scaffold / update backfill+键校验；行式解析，不引 YAML 依赖） ----

/** 声明面待校验键：点路径 + 行式判据 + 可补齐判据 + 补齐片段 */
interface DeclKey {
  path: string;
  present: (text: string) => boolean;
  canBackfill: (text: string) => boolean;
  snippet: string;
}

const DECL_KEYS: DeclKey[] = [
  {
    path: "skills.and-env-tidy.idle_days",
    present: (t) => /(^|\n)[^\S\n]*idle_days\s*:/.test(t),
    canBackfill: (t) => !/(^|\n)skills\s*:/.test(t),
    snippet: "skills:\n  and-env-tidy:\n    idle_days: 2\n",
  },
];

/** 项目声明面：不存在则 scaffold；存在则仅键校验（空头键补齐，不覆盖项目值） */
export async function deployDeclaration(opts: DeployOptions): Promise<string[]> {
  const dst = projectDeclPath(opts.targetDir);
  if (!(await pathExists(dst))) {
    const tmplPath = path.join(opts.repoRoot, "cli", "templates", "andops.yaml.template");
    let content: string;
    try {
      content = await fs.readFile(tmplPath, "utf8");
    } catch {
      return ["声明面：模板缺失（cli/templates/andops.yaml.template），跳过生成"];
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

/** 机器配置声明面（`.opencode/machines/`）：不存在则创建；存在且为空则补 `.gitkeep` 占位（不覆盖项目机器配置） */
export async function deployMachinesFace(opts: DeployOptions): Promise<string[]> {
  const dst = projectMachinesDir(opts.targetDir);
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

/** 部署清单：写 .opencode/.andops-manifest.json（部署面 + CLI 版本 + 清单结构版本） */
export async function deployManifest(opts: DeployOptions): Promise<string[]> {
  const dst = projectManifestPath(opts.targetDir);
  const skills = await listExpectedSkills(opts).catch(() => [] as string[]);
  const manifest = {
    cliVersion: CLI_VERSION,
    schema: 1,
    faces: {
      agentsMd: true,
      commands: skills,
      skills: [...skills, "_shared"],
      declarations: ["andops.yaml"],
      machines: true,
    },
  };
  await fs.mkdir(path.dirname(dst), { recursive: true });
  await fs.writeFile(dst, JSON.stringify(manifest, null, 2) + "\n", "utf8");
  return [`部署清单：已写入 ${dst}`];
}

// ---- target 校验 ----

export const SUPPORTED_TARGETS = ["opencode"] as const;

export function assertTarget(target: string): void {
  if (!SUPPORTED_TARGETS.includes(target as (typeof SUPPORTED_TARGETS)[number])) {
    throw new Error(`目标 agent "${target}" 暂不支持，当前仅支持: ${SUPPORTED_TARGETS.join(", ")}`);
  }
}

/** 部署主流程（init 与 update 共用；update 额外执行反向清理） */
export async function deploy(opts: DeployOptions): Promise<string[]> {
  const results: string[] = [];
  results.push(await copyAgentsMd(opts));
  results.push(...(await deployCommands(opts)));
  results.push(...(await copySkills(opts)));
  results.push(...(await deployDeclaration(opts)));
  results.push(...(await deployMachinesFace(opts)));
  results.push(...(await deployManifest(opts)));
  results.push(...(await pruneStale(opts)));
  return results;
}
