// 路径工具：规范化、比较键、存在性（登记表与目标项目共用）
import { promises as fs } from "node:fs";
import * as path from "node:path";

/** 统一分隔符为 `/`，去掉 Windows 下的重复盘符大小写差异交给比较键处理 */
export function toSlash(p: string): string {
  return p.replace(/\\/g, "/");
}

/** 规范化绝对路径：存在则取真实路径（消解 `..` / symlink），否则退回 `path.resolve` */
export async function normalizePath(p: string): Promise<string> {
  const abs = path.resolve(p);
  let real = abs;
  try {
    real = await fs.realpath(abs);
  } catch {
    // 目标不存在时仍以 resolve 结果作为登记键
  }
  return toSlash(real);
}

/** 比较键：Windows 大小写不敏感，其他平台原样；宽松接受反斜杠输入 */
export function pathKey(p: string): string {
  const normalized = toSlash(p);
  return process.platform === "win32" ? normalized.toLowerCase() : normalized;
}

/** 两个路径是否指向同一位置（按比较键） */
export function samePath(a: string, b: string): boolean {
  return pathKey(path.resolve(a)) === pathKey(path.resolve(b));
}

export async function pathExists(p: string): Promise<boolean> {
  try {
    await fs.access(p);
    return true;
  } catch {
    return false;
  }
}

export type PathPresence = "present" | "missing" | "unreachable";

/**
 * 判定登记项路径的可达性：
 * 存在 -> present；不存在但所在卷根存在 -> missing；卷根也不存在 -> unreachable。
 * `fs.access` 对"卷未挂载"与"目录已删"同样返回 ENOENT，故需向上取卷根。
 */
export async function inspectPath(p: string): Promise<PathPresence> {
  if (await pathExists(p)) return "present";
  const absolute = path.resolve(p);
  const root = path.parse(absolute).root;
  if (!root) return "missing";
  if (!(await pathExists(root))) return "unreachable";
  return "missing";
}

/** 去掉文件名末尾的 `.md`（command 文件 → skill id） */
export function commandIdFromFile(name: string): string {
  return name.endsWith(".md") ? name.slice(0, -3) : name;
}
