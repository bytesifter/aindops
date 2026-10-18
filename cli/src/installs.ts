// 用户级安装登记表：~/.andops/installs.json（ANDOPS_HOME 可覆盖）
//
// 设计约束（openspec change: add-andops-install-registry-and-update-all）：
// - 登记表只做索引，不复制项目 manifest 的部署面；
// - 缺失 = 空登记；损坏 / 版本不支持 = 报错，绝不静默重建；
// - 写操作走独占锁 + 同目录临时文件 rename（Windows 下尽力保证 0600）。
import { promises as fs } from "node:fs";
import * as os from "node:os";
import * as path from "node:path";
import { normalizePath, pathKey, toSlash } from "./paths.js";

export const REGISTRY_VERSION = 1;
export const REGISTRY_FILE = "installs.json";
export const LOCK_FILE = "installs.lock";

const LOCK_STALE_MS = 10 * 60 * 1000;
const LOCK_WAIT_MS = 5 * 1000;
const LOCK_RETRY_MS = 100;

export interface InstallRecord {
  path: string;
  repoRoot: string;
  registeredAt: string;
  lastUpdatedAt: string;
  cliVersion: string;
}

export interface Registry {
  version: number;
  installs: InstallRecord[];
}

export interface ReadRegistryResult {
  registry: Registry;
  warnings: string[];
  exists: boolean;
}

export class RegistryError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "RegistryError";
  }
}

/** 登记表目录：ANDOPS_HOME 优先，否则 ~/.andops */
export function resolveAndopsHome(env: NodeJS.ProcessEnv = process.env): string {
  const custom = env.ANDOPS_HOME;
  if (custom && custom.trim().length > 0) return path.resolve(custom.trim());
  return path.join(os.homedir(), ".andops");
}

export function registryPath(home?: string): string {
  return toSlash(path.join(resolveHome(home), REGISTRY_FILE));
}

function resolveHome(home?: string): string {
  return home && home.trim().length > 0 ? path.resolve(home) : resolveAndopsHome();
}

function emptyRegistry(): Registry {
  return { version: REGISTRY_VERSION, installs: [] };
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

async function loadRegistry(home: string): Promise<ReadRegistryResult> {
  const file = path.join(home, REGISTRY_FILE);
  let raw: string;
  try {
    raw = await fs.readFile(file, "utf8");
  } catch (err) {
    const code = (err as NodeJS.ErrnoException).code;
    if (code === "ENOENT") return { registry: emptyRegistry(), warnings: [], exists: false };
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
  if (obj.version !== REGISTRY_VERSION) {
    throw new RegistryError(
      `安装登记表版本不受支持：${String(obj.version)}（当前仅支持 ${REGISTRY_VERSION}）`,
    );
  }
  if (!Array.isArray(obj.installs)) {
    throw new RegistryError(`安装登记表结构非法：${toSlash(file)}（installs 应为数组）`);
  }

  const warnings: string[] = [];
  const records: InstallRecord[] = [];
  for (const [index, item] of obj.installs.entries()) {
    if (typeof item !== "object" || item === null || Array.isArray(item)) {
      throw new RegistryError(`安装登记表条目非法（第 ${index + 1} 项：应为对象）`);
    }
    const entry = item as Record<string, unknown>;
    for (const field of ["path", "repoRoot", "registeredAt", "lastUpdatedAt", "cliVersion"]) {
      if (!isNonEmptyString(entry[field])) {
        throw new RegistryError(`安装登记表条目非法（第 ${index + 1} 项：${field} 缺失或为空）`);
      }
    }
    records.push({
      path: await normalizePath(entry.path as string),
      repoRoot: await normalizePath(entry.repoRoot as string),
      registeredAt: entry.registeredAt as string,
      lastUpdatedAt: entry.lastUpdatedAt as string,
      cliVersion: entry.cliVersion as string,
    });
  }

  // 去重：同路径保留 lastUpdatedAt 较新者并警告
  const byKey = new Map<string, InstallRecord>();
  for (const record of records) {
    const key = pathKey(record.path);
    const previous = byKey.get(key);
    if (!previous) {
      byKey.set(key, record);
      continue;
    }
    const keep = newerThan(record, previous) ? record : previous;
    byKey.set(key, keep);
    warnings.push(`安装登记表存在重复项 ${record.path}，已保留最近更新的一条`);
  }

  return {
    registry: { version: REGISTRY_VERSION, installs: [...byKey.values()] },
    warnings,
    exists: true,
  };
}

/** 读取登记表（不创建目录、不写文件） */
export async function readRegistry(home?: string): Promise<ReadRegistryResult> {
  return loadRegistry(resolveHome(home));
}

function serializeRegistry(registry: Registry): string {
  const installs = registry.installs.map((record) => ({
    path: record.path,
    repoRoot: record.repoRoot,
    registeredAt: record.registeredAt,
    lastUpdatedAt: record.lastUpdatedAt,
    cliVersion: record.cliVersion,
  }));
  return JSON.stringify({ version: REGISTRY_VERSION, installs }, null, 2) + "\n";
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

export interface UpsertInput {
  path: string;
  repoRoot: string;
  at?: string;
  cliVersion?: string;
  /** 已登记项是否更新 repoRoot（默认 true；`--all --repo` 覆盖时传 false） */
  updateRepoRoot?: boolean;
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
  const repoRoot = await normalizePath(input.repoRoot);
  const key = pathKey(recordPath);

  return mutate<UpsertResult>(home, (registry) => {
    const index = registry.installs.findIndex((record) => pathKey(record.path) === key);
    if (index >= 0) {
      const existing = registry.installs[index];
      const updated: InstallRecord = {
        ...existing,
        repoRoot: input.updateRepoRoot === false ? existing.repoRoot : repoRoot,
        lastUpdatedAt: at,
        cliVersion,
      };
      registry.installs[index] = updated;
      return { changed: true, value: { record: updated, added: false } };
    }
    const record: InstallRecord = {
      path: recordPath,
      repoRoot,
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
  /** 提供则重钉 repoRoot；null / 省略保持原值 */
  repoRoot?: string | null;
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
  const repoRoot = options.repoRoot ? await normalizePath(options.repoRoot) : null;
  return mutate(resolved, (current) => {
    const index = current.installs.findIndex((record) => pathKey(record.path) === key);
    if (index < 0) return { changed: false, value: false };
    const existing = current.installs[index];
    current.installs[index] = {
      ...existing,
      repoRoot: repoRoot ?? existing.repoRoot,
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
