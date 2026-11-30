// 一次性迁移：旧 and / aind-* / .andops* -> aind / aind-* / .aindops*
// 设计：openspec/changes/rename-aindops-surface/design.md D4/D5；本命令下一版移除。
import { promises as fs, existsSync, readdirSync } from "node:fs";
import os from "node:os";
import path from "node:path";

import type { ParsedArgs } from "./args.js";
import { buildUpdatePlan, applyUpdate } from "./opencode.js";
import { hostProfile, SUPPORTED_TARGETS } from "./hosts.js";
import { readRegistry } from "./installs.js";

type HostId = (typeof SUPPORTED_TARGETS)[number];

interface UpgradeItem {
  project: string;
  host: string | null;
  status: "migrated" | "already-migrated" | "blocked" | "dry-run" | "skipped" | "failed";
  backup?: string;
  actions: string[];
  warnings: string[];
}

async function treeStats(dir: string): Promise<{ files: number; bytes: number }> {
  let files = 0;
  let bytes = 0;
  const entries = existsSync(dir) ? await fs.readdir(dir, { withFileTypes: true }) : [];
  for (const entry of entries) {
    const p = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      const sub = await treeStats(p);
      files += sub.files;
      bytes += sub.bytes;
    } else if (entry.isFile()) {
      files += 1;
      bytes += (await fs.stat(p)).size;
    }
  }
  return { files, bytes };
}

async function backupHost(project: string, hostDir: string, stamp: string): Promise<string> {
  const dest = path.join(os.homedir(), ".aindops", "backup", stamp, path.basename(project), hostDir);
  await fs.mkdir(path.dirname(dest), { recursive: true });
  await fs.cp(path.join(project, hostDir), dest, { recursive: true, force: true });
  return dest;
}

function hasLegacySurface(project: string, target: HostId): boolean {
  const host = hostProfile(target).hostDir;
  const base = path.join(project, host);
  if (existsSync(path.join(base, "andops.yaml")) || existsSync(path.join(base, ".andops-manifest.json"))) {
    return true;
  }
  try {
    return readdirSync(path.join(base, "skills"), { withFileTypes: true }).some(
      (entry) => entry.isDirectory() && entry.name.startsWith("and-"),
    );
  } catch {
    return false;
  }
}

async function migrateDeclaration(project: string, hostDir: string): Promise<string[]> {
  const oldPath = path.join(project, hostDir, "andops.yaml");
  const newPath = path.join(project, hostDir, "aindops.yaml");
  const actions: string[] = [];
  if (existsSync(oldPath) && !existsSync(newPath)) {
    await fs.rename(oldPath, newPath);
    actions.push("声明面：andops.yaml -> aindops.yaml");
  } else if (existsSync(oldPath) && existsSync(newPath)) {
    await fs.rm(oldPath, { force: true });
    actions.push("声明面：旧 andops.yaml 已删除（保留 aindops.yaml）");
  }
  return actions;
}

async function migrateProject(
  project: string,
  repoRoot: string,
  dryRun: boolean,
  stamp: string,
): Promise<UpgradeItem[]> {
  const items: UpgradeItem[] = [];
  for (const target of SUPPORTED_TARGETS) {
    if (!hasLegacySurface(project, target)) continue;
    const hostDir = hostProfile(target).hostDir;
    const item: UpgradeItem = { project, host: hostDir, status: "skipped", actions: [], warnings: [] };
    try {
      if (dryRun) {
        const plan = await buildUpdatePlan({ repoRoot, targetDir: project, target });
        item.status = "dry-run";
        item.actions.push(
          `声明：${plan.declaration.action}（旧 andops.yaml -> aindops.yaml）`,
          `技能：${plan.skills.length} 项计划`,
          `命令：${plan.commands.length} 项计划`,
          `旧面：${plan.stale.length} 项将清理`,
          `清单：${plan.manifest.targetPath}`,
        );
        item.warnings.push(...plan.warnings);
        items.push(item);
        continue;
      }
      item.backup = await backupHost(project, hostDir, stamp);
      item.actions.push(...(await migrateDeclaration(project, hostDir)));
      const plan = await buildUpdatePlan({ repoRoot, targetDir: project, target });
      if (plan.blockers.length > 0) {
        item.status = "blocked";
        item.warnings.push(...plan.blockers);
        items.push(item);
        continue;
      }
      const result = await applyUpdate(plan);
      item.status = result.status === "blocked" ? "blocked" : result.status === "partial" ? "failed" : "migrated";
      item.actions.push(...result.actions);
      item.warnings.push(...result.warnings);
      if (result.status !== "blocked") {
        const legacyManifest = path.join(project, hostDir, ".andops-manifest.json");
        const newManifest = path.join(project, hostDir, ".aindops-manifest.json");
        if (existsSync(legacyManifest) && existsSync(newManifest)) {
          await fs.rm(legacyManifest, { force: true });
          item.actions.push("已删除旧部署清单 .andops-manifest.json");
        }
        for (const dir of ["business", "defaults", "team"]) {
          const ledger = path.join(project, "norms", dir, ".andops-norms.json");
          if (existsSync(ledger)) {
            await fs.rm(ledger, { force: true });
            item.actions.push(`已删除退役台账 norms/${dir}/.andops-norms.json`);
          }
        }
      }
    } catch (err) {
      item.status = "failed";
      item.warnings.push((err as Error).message);
    }
    items.push(item);
  }
  if (items.length === 0) {
    items.push({ project, host: null, status: "already-migrated", actions: [], warnings: [] });
  }
  return items;
}

async function collectFiles(dir: string, base = ""): Promise<string[]> {
  const out: string[] = [];
  const entries = existsSync(dir) ? await fs.readdir(dir, { withFileTypes: true }) : [];
  for (const entry of entries) {
    const rel = base ? path.join(base, entry.name) : entry.name;
    if (entry.isDirectory()) {
      out.push(...(await collectFiles(path.join(dir, entry.name), rel)));
    } else if (entry.isFile()) {
      out.push(rel);
    }
  }
  return out;
}

async function verifySubset(oldDir: string, newDir: string): Promise<{ ok: boolean; files: number; bytes: number }> {
  const files = await collectFiles(oldDir);
  let bytes = 0;
  for (const rel of files) {
    const oldStat = await fs.stat(path.join(oldDir, rel));
    bytes += oldStat.size;
    try {
      const newStat = await fs.stat(path.join(newDir, rel));
      if (newStat.size !== oldStat.size) return { ok: false, files: files.length, bytes };
    } catch {
      return { ok: false, files: files.length, bytes };
    }
  }
  return { ok: true, files: files.length, bytes };
}

async function migrateHome(dryRun: boolean, stamp: string): Promise<UpgradeItem> {
  const oldHome = path.join(os.homedir(), ".andops");
  const newHome = path.join(os.homedir(), ".aindops");
  const item: UpgradeItem = { project: oldHome, host: null, status: "skipped", actions: [], warnings: [] };
  if (!existsSync(oldHome)) {
    item.status = "already-migrated";
    return item;
  }
  if (dryRun) {
    item.status = "dry-run";
    item.actions.push(
      existsSync(newHome) ? "新根已存在：保留新根，备份后删除旧根" : "将复制旧根到新根并删除旧根",
    );
    return item;
  }
  const before = await treeStats(oldHome);
  item.backup = path.join(os.homedir(), ".aindops", "backup", stamp, "home-andops");
  await fs.mkdir(path.dirname(item.backup), { recursive: true });
  await fs.cp(oldHome, item.backup, { recursive: true, force: true });
  await fs.cp(oldHome, newHome, { recursive: true, force: false });
  const verified = await verifySubset(oldHome, newHome);
  if (!verified.ok) {
    item.status = "failed";
    item.warnings.push(
      `守恒核对失败：旧根 ${before.files} 文件 / ${before.bytes} 字节未全部落入新根（已核对 ${verified.files} 文件；旧根保留）`,
    );
    return item;
  }
  await fs.rm(oldHome, { recursive: true, force: true });
  item.status = "migrated";
  item.actions.push(`守恒核对通过：${before.files} 文件 / ${before.bytes} 字节（新根含备份，按子集核对）`, "已删除旧根 ~/.andops");
  return item;
}

function renderText(items: UpgradeItem[]): string {
  const lines: string[] = [];
  for (const item of items) {
    const where = item.host ? `${item.project} [${item.host}]` : item.project;
    lines.push(`${item.status.toUpperCase()} ${where}`);
    if (item.backup) lines.push(`  备份：${item.backup}`);
    for (const a of item.actions) lines.push(`  - ${a}`);
    for (const w of item.warnings) lines.push(`  ! ${w}`);
  }
  return lines.join("\n") + "\n";
}

export async function runUpgrade(args: ParsedArgs): Promise<number> {
  const stamp = new Date().toISOString().replace(/[:.]/g, "-");
  const items: UpgradeItem[] = [];
  const repoRoot = args.repo || (await readRegistry()).registry.source.repoRoot || process.cwd();
  const homeOnly = args.home && !args.all && args.projects.length === 0 && !args.repo;
  if (!homeOnly && !args.all && args.projects.length === 0 && !args.repo) {
    process.stderr.write("✗ upgrade 需要 --all / --project <path> / --repo <path> / --home 之一\n");
    return 1;
  }
  if (args.home) items.push(await migrateHome(args.dryRun, stamp));
  if (args.all) {
    const read = await readRegistry();
    for (const warning of read.warnings) process.stderr.write(`! ${warning}\n`);
    for (const record of read.registry.installs) {
      items.push(...(await migrateProject(record.path, repoRoot, args.dryRun, stamp)));
    }
  } else {
    for (const project of args.projects) {
      items.push(...(await migrateProject(path.resolve(project), repoRoot, args.dryRun, stamp)));
    }
  }
  if (args.repo && !args.home) {
    items.push(...(await migrateProject(path.resolve(args.repo), repoRoot, args.dryRun, stamp)));
  }
  const failed = items.some((i) => i.status === "failed" || i.status === "blocked");
  if (args.json) {
    process.stdout.write(JSON.stringify({ command: "upgrade", repoRoot, dryRun: args.dryRun, items }, null, 2) + "\n");
  } else {
    process.stdout.write(renderText(items));
  }
  return failed ? 1 : 0;
}
