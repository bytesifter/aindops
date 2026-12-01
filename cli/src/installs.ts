// 用户级安装登记表：~/.aindops/installs.json（AINDOPS_HOME 可覆盖）
//
// 设计约束（openspec change: rework-installs-registry）：
// - v2：源提升为顶层唯一 `source.repoRoot`，登记项不再存 `repoRoot`；
// - 读兼容 v1（逐条 repoRoot），写一律落 v2；
// - 缺失 = 空登记；损坏 / 版本不支持 = 报错，绝不静默重建；
// - 全局源写入分 none / seed / pin 三态（见 SourceIntent）；
// - 写操作走独占锁 + 同目录临时文件 rename（Windows 下尽力保证 0600）。
import { promises as fs, existsSync } from "node:fs";
import * as os from "node:os";
import * as path from "node:path";
import { normalizePath, pathExists, pathKey, toSlash } from "./paths.js";
import { detectLinkedWorktree, isValidRepoRoot } from "./project.js";

export const REGISTRY_VERSION = 2;
export const LEGACY_REGISTRY_VERSION = 1;
export const REGISTRY_FILE = "installs.json";
export const LOCK_FILE = "installs.lock";

const LOCK_STALE_MS = 10 * 60 * 1000;
const LOCK_WAIT_MS = 5 * 1000;
const LOCK_RETRY_MS = 100;

export interface InstallRecord {
  path: string;
  registeredAt: string;
  lastUpdatedAt: string;
  cliVersion: string;
}

export interface RegistrySource {
  repoRoot: string | null;
}

export interface Registry {
  version: number;
  source: RegistrySource;
  installs: InstallRecord[];
}

/** `none` 不写；`seed` 仅在源为空时写；`pin` 无条件覆盖 */
export type SourceWriteMode = "none" | "seed" | "pin";

export interface SourceIntent {
  mode: SourceWriteMode;
  repoRoot?: string;
}

export interface ReadRegistryResult {
  registry: Registry;
  warnings: string[];
  exists: boolean;
  /** 磁盘上的结构版本；文件缺失时为 null */
  fileVersion: number | null;
  /** v1 逐条 repoRoot（仅用于只读展示），key 为 pathKey */
  legacyRepoRoots: Record<string, string>;
}

export class RegistryError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "RegistryError";
  }
}

/** 登记表目录：AINDOPS_HOME 优先（旧名 ANDOPS_HOME 兼容读一版，告警），否则 ~/.aindops（旧根 ~/.andops 回退读 + 告警） */
let legacyHomeWarned = false;
function warnLegacyHome(message: string): void {
  if (legacyHomeWarned) return;
  legacyHomeWarned = true;
  process.stderr.write(`[aindops] ${message}\n`);
}

export function resolveAndopsHome(env: NodeJS.ProcessEnv = process.env): string {
  const custom = env.AINDOPS_HOME;
  if (custom && custom.trim().length > 0) return path.resolve(custom.trim());
  const legacyCustom = env.ANDOPS_HOME;
  if (legacyCustom && legacyCustom.trim().length > 0) {
    warnLegacyHome("环境变量 ANDOPS_HOME 已更名 AINDOPS_HOME（本版兼容读取；请改用新名）");
    return path.resolve(legacyCustom.trim());
  }
  const nuHome = path.join(os.homedir(), ".aindops");
  if (existsSync(nuHome)) return nuHome;
  const legacyHome = path.join(os.homedir(), ".andops");
  if (existsSync(legacyHome)) {
    warnLegacyHome("~/.andops 已更名 ~/.aindops（本版兼容读取；请迁移目录内容到新根）");
    return legacyHome;
  }
  return nuHome;
}

export function registryPath(home?: string): string {
  return toSlash(path.join(resolveHome(home), REGISTRY_FILE));
}

function resolveHome(home?: string): string {
  return home && home.trim().length > 0 ? path.resolve(home) : resolveAndopsHome();
}

function emptyRegistry(): Registry {
  return { version: REGISTRY_VERSION, source: { repoRoot: null }, installs: [] };
}

function isNonEmptyString(value: unknown): value is string {
  return typeof value === "string" && value.trim().length > 0;
}

function newerThan(a: InstallRecord, b: InstallRecord): boolean {
  const ta = Date.parse(a.lastUpdatedAt);
  const tb = Date.parse(b.lastUpdatedAt);
  if (Number.isNaN(ta) || Number.isNaN(tb)) return a.lastUpdatedAt > b.lastUpdatedAt;
  return ta > tb;
}

/** 可作为全局源的目录：有效 AINDops 仓库且不是 linked worktree */
async function isStableRepoRoot(candidate: string): Promise<boolean> {
  if (!(await isValidRepoRoot(candidate))) return false;
  const worktree = await detectLinkedWorktree(candidate);
  return !worktree.linked;
}

interface ParsedEntry {
  record: InstallRecord;
  /** v1 的逐条源，仅用于展示 */
  repoRoot?: string;
}

async function loadRegistry(home: string): Promise<ReadRegistryResult> {
  const file = path.join(home, REGISTRY_FILE);
  let raw: string;
  try {
    raw = await fs.readFile(file, "utf8");
  } catch (err) {
    const code = (err as NodeJS.ErrnoException).code;
    if (code === "ENOENT") {
      return {
        registry: emptyRegistry(),
        warnings: [],
        exists: false,
        fileVersion: null,
        legacyRepoRoots: {},
      };
    }
    throw new RegistryError(`读取安装登记表失败：${toSlash(file)}（${(err as Error).message}）`);
  }

  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    throw new RegistryError(
      `安装登记表不是合法 JSON：${toSlash(file)}（请修复或删除后重试，CLI 不会自动重建）`,
    );
  }
  if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
    throw new RegistryError(`安装登记表结构非法：${toSlash(file)}（应为对象）`);
  }
  const obj = parsed as Record<string, unknown>;
  const fileVersion = obj.version;
  if (fileVersion !== LEGACY_REGISTRY_VERSION && fileVersion !== REGISTRY_VERSION) {
    throw new RegistryError(
      `安装登记表版本不受支持：${String(fileVersion)}（当前支持 ${LEGACY_REGISTRY_VERSION}、${REGISTRY_VERSION}）`,
    );
  }
  if (!Array.isArray(obj.installs)) {
    throw new RegistryError(`安装登记表结构非法：${toSlash(file)}（installs 应为数组）`);
  }

  let sourceRepoRoot: string | null = null;
  if (fileVersion === REGISTRY_VERSION) {
    const source = obj.source;
    if (typeof source !== "object" || source === null || Array.isArray(source)) {
      throw new RegistryError(`安装登记表结构非法：${toSlash(file)}（source 应为对象）`);
    }
    const value = (source as Record<string, unknown>).repoRoot;
    if (value !== null && !isNonEmptyString(value)) {
      throw new RegistryError(
        `安装登记表结构非法：${toSlash(file)}（source.repoRoot 应为非空字符串或 null）`,
      );
    }
    sourceRepoRoot = value === null ? null : await normalizePath(value);
  }

  const warnings: string[] = [];
  const entries: ParsedEntry[] = [];
  for (const [index, item] of obj.installs.entries()) {
    if (typeof item !== "object" || item === null || Array.isArray(item)) {
      throw new RegistryError(`安装登记表条目非法（第 ${index + 1} 项：应为对象）`);
    }
    const entry = item as Record<string, unknown>;
    const fields =
      fileVersion === LEGACY_REGISTRY_VERSION
        ? ["path", "repoRoot", "registeredAt", "lastUpdatedAt", "cliVersion"]
        : ["path", "registeredAt", "lastUpdatedAt", "cliVersion"];
    for (const field of fields) {
      if (!isNonEmptyString(entry[field])) {
        throw new RegistryError(`安装登记表条目非法（第 ${index + 1} 项：${field} 缺失或为空）`);
      }
    }
    entries.push({
      record: {
        path: await normalizePath(entry.path as string),
        registeredAt: entry.registeredAt as string,
        lastUpdatedAt: entry.lastUpdatedAt as string,
        cliVersion: entry.cliVersion as string,
      },
      repoRoot:
        fileVersion === LEGACY_REGISTRY_VERSION
          ? await normalizePath(entry.repoRoot as string)
          : undefined,
    });
  }

  // v1 -> v2：取数组顺序中第一条"有效仓库且非 linked worktree"的 repoRoot
  if (fileVersion === LEGACY_REGISTRY_VERSION) {
    for (const entry of entries) {
      if (!entry.repoRoot) continue;
      if (await isStableRepoRoot(entry.repoRoot)) {
        sourceRepoRoot = entry.repoRoot;
        break;
      }
    }
  }

  // 去重：同路径保留 lastUpdatedAt 较新者并警告
  const byKey = new Map<string, ParsedEntry>();
  for (const entry of entries) {
    const key = pathKey(entry.record.path);
    const previous = byKey.get(key);
    if (!previous) {
      byKey.set(key, entry);
      continue;
    }
    const keep = newerThan(entry.record, previous.record) ? entry : previous;
    byKey.set(key, keep);
    warnings.push(`安装登记表存在重复项 ${entry.record.path}，已保留最近更新的一条`);
  }

  const legacyRepoRoots: Record<string, string> = {};
  for (const [key, entry] of byKey) {
    if (entry.repoRoot) legacyRepoRoots[key] = entry.repoRoot;
  }

  return {
    registry: {
      version: REGISTRY_VERSION,
      source: { repoRoot: sourceRepoRoot },
      installs: [...byKey.values()].map((entry) => entry.record),
    },
    warnings,
    exists: true,
    fileVersion,
    legacyRepoRoots,
  };
}

/** 读取登记表（不创建目录、不写文件、不触发迁移） */
export async function readRegistry(home?: string): Promise<ReadRegistryResult> {
  return loadRegistry(resolveHome(home));
}

function serializeRegistry(registry: Registry): string {
  const installs = registry.installs.map((record) => ({
    path: record.path,
    registeredAt: record.registeredAt,
    lastUpdatedAt: record.lastUpdatedAt,
    cliVersion: record.cliVersion,
  }));
  return (
    JSON.stringify(
      { version: REGISTRY_VERSION, source: { repoRoot: registry.source.repoRoot }, installs },
      null,
      2,
    ) + "\n"
  );
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

/** 独占创建锁；stale（10 分钟）自动回收，最多等待 5 秒 */
async function acquireLock(home: string): Promise<() => Promise<void>> {
  const lockPath = path.join(home, LOCK_FILE);
  const started = Date.now();
  for (;;) {
    try {
      const handle = await fs.open(lockPath, "wx", 0o600);
      try {
        await handle.writeFile(JSON.stringify({ pid: process.pid, at: new Date().toISOString() }));
      } finally {
        await handle.close();
      }
      return async () => {
        await fs.rm(lockPath, { force: true }).catch(() => undefined);
      };
    } catch (err) {
      const code = (err as NodeJS.ErrnoException).code;
      if (code !== "EEXIST") throw err;
      try {
        const stat = await fs.stat(lockPath);
        if (Date.now() - stat.mtimeMs > LOCK_STALE_MS) {
          await fs.rm(lockPath, { force: true }).catch(() => undefined);
          continue;
        }
      } catch {
        // 锁刚被释放
      }
      if (Date.now() - started > LOCK_WAIT_MS) {
        throw new RegistryError(`安装登记表被占用（${toSlash(lockPath)}），请稍后重试`);
      }
      await sleep(LOCK_RETRY_MS);
    }
  }
}

/** 原子写：同目录临时文件 + rename；失败不留半文件 */
async function atomicWrite(file: string, content: string): Promise<void> {
  const dir = path.dirname(file);
  const tmp = path.join(
    dir,
    `.installs.${process.pid}.${Date.now()}.${Math.random().toString(36).slice(2)}.tmp`,
  );
  try {
    await fs.writeFile(tmp, content, { encoding: "utf8", mode: 0o600 });
    try {
      await fs.rename(tmp, file);
    } catch (err) {
      const code = (err as NodeJS.ErrnoException).code;
      // Windows 下 rename 覆盖既有文件可能返回 EPERM/EACCES/EEXIST
      if (process.platform === "win32" && (code === "EPERM" || code === "EACCES" || code === "EEXIST")) {
        await fs.rm(file, { force: true });
        await fs.rename(tmp, file);
      } else {
        throw err;
      }
    }
    await fs.chmod(file, 0o600).catch(() => undefined);
  } catch (err) {
    await fs.rm(tmp, { force: true }).catch(() => undefined);
    throw err;
  }
}

interface Mutation<T> {
  changed: boolean;
  value: T;
}

async function mutate<T>(home: string | undefined, fn: (registry: Registry) => Mutation<T>): Promise<T> {
  const resolved = resolveHome(home);
  await fs.mkdir(resolved, { recursive: true, mode: 0o700 });
  await fs.chmod(resolved, 0o700).catch(() => undefined);
  const release = await acquireLock(resolved);
  try {
    const { registry } = await loadRegistry(resolved);
    const { changed, value } = fn(registry);
    if (changed) {
      await atomicWrite(path.join(resolved, REGISTRY_FILE), serializeRegistry(registry));
    }
    return value;
  } finally {
    await release();
  }
}

/** 应用源写入意图（已规范化）；返回是否发生变化 */
function applySource(registry: Registry, intent: SourceIntent | null): boolean {
  if (!intent || intent.mode === "none" || !intent.repoRoot) return false;
  if (intent.mode === "pin") {
    registry.source.repoRoot = intent.repoRoot;
    return true;
  }
  if (registry.source.repoRoot === null) {
    registry.source.repoRoot = intent.repoRoot;
    return true;
  }
  return false;
}

async function normalizeIntent(intent?: SourceIntent): Promise<SourceIntent | null> {
  if (!intent || intent.mode === "none") return null;
  if (!intent.repoRoot || intent.repoRoot.trim().length === 0) return null;
  return { mode: intent.mode, repoRoot: await normalizePath(intent.repoRoot) };
}

export interface UpsertInput {
  path: string;
  at?: string;
  cliVersion?: string;
  /** 全局源写入意图；省略或 none 表示不碰源 */
  source?: SourceIntent;
}

export interface UpsertResult {
  record: InstallRecord;
  added: boolean;
}

/** 新增或更新登记项：保留 registeredAt，刷新 lastUpdatedAt / cliVersion */
export async function upsert(input: UpsertInput, home?: string): Promise<UpsertResult> {
  const at = input.at ?? new Date().toISOString();
  const cliVersion = input.cliVersion ?? "0.0.0";
  const recordPath = await normalizePath(input.path);
  const key = pathKey(recordPath);
  const intent = await normalizeIntent(input.source);

  return mutate<UpsertResult>(home, (registry) => {
    applySource(registry, intent);
    const index = registry.installs.findIndex((record) => pathKey(record.path) === key);
    if (index >= 0) {
      const updated: InstallRecord = {
        ...registry.installs[index],
        lastUpdatedAt: at,
        cliVersion,
      };
      registry.installs[index] = updated;
      return { changed: true, value: { record: updated, added: false } };
    }
    const record: InstallRecord = {
      path: recordPath,
      registeredAt: at,
      lastUpdatedAt: at,
      cliVersion,
    };
    registry.installs.push(record);
    return { changed: true, value: { record, added: true } };
  });
}

export interface TouchOptions {
  at?: string;
  cliVersion?: string;
  /** 全局源写入意图；省略或 none 表示不碰源 */
  source?: SourceIntent;
}

/** 只更新已有登记项：不存在时返回 false，不新增、不创建登记目录 */
export async function touch(recordPath: string, options: TouchOptions = {}, home?: string): Promise<boolean> {
  const resolved = resolveHome(home);
  const normalized = await normalizePath(recordPath);
  const key = pathKey(normalized);
  const { registry } = await loadRegistry(resolved);
  if (!registry.installs.some((record) => pathKey(record.path) === key)) return false;

  const at = options.at ?? new Date().toISOString();
  const cliVersion = options.cliVersion ?? "0.0.0";
  const intent = await normalizeIntent(options.source);
  return mutate(resolved, (current) => {
    const index = current.installs.findIndex((record) => pathKey(record.path) === key);
    if (index < 0) return { changed: false, value: false };
    applySource(current, intent);
    current.installs[index] = {
      ...current.installs[index],
      lastUpdatedAt: at,
      cliVersion,
    };
    return { changed: true, value: true };
  });
}

/** `--all` 语义别名：只更新已有项 */
export async function updateExistingOnly(
  recordPath: string,
  options: TouchOptions = {},
  home?: string,
): Promise<boolean> {
  return touch(recordPath, options, home);
}

export interface RemoveResult {
  removed: string[];
  notFound: string[];
}

/** 从登记表移除指定路径（精确匹配规范化绝对路径）；不触碰项目文件 */
export async function remove(paths: string[], home?: string): Promise<RemoveResult> {
  const resolved = resolveHome(home);
  const normalized = await Promise.all(paths.map((p) => normalizePath(p)));
  const { registry: current } = await loadRegistry(resolved);
  const existingKeys = new Set(current.installs.map((record) => pathKey(record.path)));
  const matched = normalized.filter((p) => existingKeys.has(pathKey(p)));
  const notFound = normalized.filter((p) => !existingKeys.has(pathKey(p)));
  if (matched.length === 0) return { removed: [], notFound };

  const matchedKeys = new Set(matched.map((p) => pathKey(p)));
  const removed = await mutate(resolved, (registry) => {
    const kept: InstallRecord[] = [];
    const removedPaths: string[] = [];
    for (const record of registry.installs) {
      if (matchedKeys.has(pathKey(record.path))) removedPaths.push(record.path);
      else kept.push(record);
    }
    registry.installs = kept;
    return { changed: removedPaths.length > 0, value: removedPaths };
  });
  return { removed, notFound };
}

/** init/update 写登记前的可写预检：创建目录并试写临时文件 */
export async function preflightRegistry(home?: string): Promise<void> {
  const resolved = resolveHome(home);
  try {
    await fs.mkdir(resolved, { recursive: true, mode: 0o700 });
    await fs.chmod(resolved, 0o700).catch(() => undefined);
    const probe = path.join(resolved, `.write-test-${process.pid}-${Date.now()}`);
    await fs.writeFile(probe, "", { encoding: "utf8", mode: 0o600 });
    await fs.rm(probe, { force: true });
  } catch (err) {
    throw new RegistryError(
      `安装登记表目录不可写：${toSlash(resolved)}（${(err as Error).message}）`,
    );
  }
}

/** 按规范化路径查找登记项（对入参再做一次 realpath，兼容短路径 / symlink） */
export async function findInstall(
  registry: Registry,
  targetPath: string,
): Promise<InstallRecord | null> {
  const key = pathKey(await normalizePath(targetPath));
  return registry.installs.find((record) => pathKey(record.path) === key) ?? null;
}
