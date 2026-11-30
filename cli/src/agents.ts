// AGENTS.md 指针：模板渲染、内容规范化 / 哈希、legacy 判定与归属分类
import { createHash } from "node:crypto";
import { promises as fs } from "node:fs";
import * as path from "node:path";
import { pathExists, samePath } from "./paths.js";

export const POINTER_MARKER = "<!-- andops:pointer -->";

/** 旧模板正文（去掉标题与 AGENTS.md 指针行后应恰好剩余这两句） */
export const LEGACY_BODY = [
  "本项目遵循团队规范体系（AINDops）：",
  "项目目录结构规范的唯一权威源为 `openspec/config.yaml` 的 context 字段。",
];

/**
 * 规范化 AGENTS 内容：去 BOM、CRLF/CR → LF、逐行去尾随空白、
 * 尾部空行折叠、保留一个结尾换行。
 */
export function normalizeContent(text: string): string {
  let normalized = text.replace(/^\uFEFF/, "");
  normalized = normalized.replace(/\r\n?/g, "\n");
  const lines = normalized.split("\n").map((line) => line.replace(/[ \t]+$/g, ""));
  while (lines.length > 0 && lines[lines.length - 1] === "") lines.pop();
  if (lines.length === 0) return "";
  return lines.join("\n") + "\n";
}

/** 规范化内容的 SHA-256（manifest.agentsMdSha256） */
export function sha256(text: string): string {
  return createHash("sha256").update(normalizeContent(text), "utf8").digest("hex");
}

export function hasPointerMarker(text: string): boolean {
  return normalizeContent(text)
    .split("\n")
    .some((line) => line.trim() === POINTER_MARKER);
}

/**
 * legacy 指针判定：去掉首个标题行、去掉仅由路径/URL 组成且以 AGENTS.md 结尾的
 * 指针行、忽略空行后，剩余非空行恰好是旧模板正文。
 */
export function isLegacyPointer(text: string): boolean {
  const lines = normalizeContent(text).split("\n");
  let index = 0;
  while (index < lines.length && lines[index].trim() === "") index++;
  if (index < lines.length && /^#\s+\S/.test(lines[index].trim())) index++;

  const remaining: string[] = [];
  for (; index < lines.length; index++) {
    const line = lines[index].trim();
    if (line === "") continue;
    // 路径 / URL 形式（无空白）且以 AGENTS.md 结尾
    if (/^\S*AGENTS\.md$/.test(line)) continue;
    remaining.push(line);
  }
  return (
    remaining.length === LEGACY_BODY.length &&
    remaining.every((line, i) => line === LEGACY_BODY[i])
  );
}

/** 读取并渲染 AGENTS.md 模板（返回规范化内容；模板缺失抛错） */
export async function renderAgentsTemplate(repoRoot: string, targetDir: string): Promise<string> {
  const templatePath = path.join(repoRoot, "cli", "templates", "AGENTS.md.template");
  let template: string;
  try {
    template = await fs.readFile(templatePath, "utf8");
  } catch {
    throw new Error(
      `AGENTS.md 模板缺失（${templatePath}），请确认 AINDops 仓库包含 cli/templates/AGENTS.md.template`,
    );
  }
  const content = template
    .replaceAll("{{PROJECT_NAME}}", path.basename(targetDir))
    .replaceAll("{{AINDOPS_REPO}}", path.resolve(repoRoot).replace(/\\/g, "/"));
  return normalizeContent(content);
}

export type AgentsAction = "create" | "refresh" | "noop" | "blocked" | "skip";

export interface AgentsClassification {
  action: AgentsAction;
  targetPath: string;
  /** create / refresh 时为待写入内容 */
  content: string | null;
  /** 应写入 manifest 的哈希：创建/刷新/等价为新哈希，blocked 保留旧哈希，源仓库为 null */
  sha: string | null;
  /** 计划时文件内容的哈希（文件不存在为 null） */
  currentSha: string | null;
  reason: string;
}

export interface ClassifyAgentsOptions {
  repoRoot: string;
  targetDir: string;
  /** manifest 中已有的 agentsMdSha256（缺失为 null） */
  manifestSha: string | null;
  /** update --force-agents：blocked 转 refresh */
  force?: boolean;
}

/** 按「内容等价 / 标记 + 哈希 / legacy 结构 / 自定义内容」分类 AGENTS.md */
export async function classifyAgents(options: ClassifyAgentsOptions): Promise<AgentsClassification> {
  const targetPath = path.join(options.targetDir, "AGENTS.md");

  if (samePath(options.targetDir, options.repoRoot)) {
    return {
      action: "skip",
      targetPath,
      content: null,
      sha: null,
      currentSha: null,
      reason: "源仓库跳过（目标即 AINDops 源仓库，已有权威路由表）",
    };
  }

  const rendered = await renderAgentsTemplate(options.repoRoot, options.targetDir);
  const renderedSha = sha256(rendered);

  let current: string | null = null;
  try {
    current = await fs.readFile(targetPath, "utf8");
  } catch (err) {
    const code = (err as NodeJS.ErrnoException).code;
    if (code !== "ENOENT") throw err;
  }

  if (current === null) {
    return {
      action: "create",
      targetPath,
      content: rendered,
      sha: renderedSha,
      currentSha: null,
      reason: "AGENTS.md 不存在",
    };
  }

  const normalized = normalizeContent(current);
  const currentSha = sha256(normalized);

  if (normalized === rendered) {
    return {
      action: "noop",
      targetPath,
      content: null,
      sha: renderedSha,
      currentSha,
      reason: "AGENTS.md 内容与模板渲染结果等价",
    };
  }

  if (hasPointerMarker(normalized)) {
    if (!options.manifestSha) {
      return {
        action: "refresh",
        targetPath,
        content: rendered,
        sha: renderedSha,
        currentSha,
        reason: "AGENTS.md 含 aindops 标记但 manifest 无哈希（旧版安装）",
      };
    }
    if (options.manifestSha === currentSha) {
      return {
        action: "refresh",
        targetPath,
        content: rendered,
        sha: renderedSha,
        currentSha,
        reason: "AGENTS.md 含 aindops 标记且哈希匹配",
      };
    }
    if (options.force) {
      return {
        action: "refresh",
        targetPath,
        content: rendered,
        sha: renderedSha,
        currentSha,
        reason: "AGENTS.md 哈希不匹配，--force-agents 强制刷新",
      };
    }
    return {
      action: "blocked",
      targetPath,
      content: null,
      sha: options.manifestSha,
      currentSha,
      reason: "AGENTS.md 含 aindops 标记但哈希不匹配（用户修改过），未覆盖",
    };
  }

  if (isLegacyPointer(normalized)) {
    return {
      action: "refresh",
      targetPath,
      content: rendered,
      sha: renderedSha,
      currentSha,
      reason: "AGENTS.md 为旧版指针结构",
    };
  }

  if (options.force) {
    return {
      action: "refresh",
      targetPath,
      content: rendered,
      sha: renderedSha,
      currentSha,
      reason: "AGENTS.md 含自定义内容，--force-agents 强制刷新",
    };
  }

  return {
    action: "blocked",
    targetPath,
    content: null,
    sha: options.manifestSha ?? null,
    currentSha,
    reason: "AGENTS.md 无 aindops 标记且含自定义内容，未覆盖",
  };
}

/** 目标项目是否已有 AGENTS.md（init 严格中断判据） */
export async function agentsFileExists(targetDir: string): Promise<boolean> {
  return pathExists(path.join(targetDir, "AGENTS.md"));
}
