import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as path from "node:path";
import { tempDir, cleanup, readRegistry, writeRegistry, makeFakeRepo } from "./helpers.mjs";
import {
  findInstall,
  preflightRegistry,
  readRegistry as readRegistryModule,
  registryPath,
  remove,
  resolveAndopsHome,
  touch,
  updateExistingOnly,
  upsert,
  RegistryError,
  REGISTRY_VERSION,
  LEGACY_REGISTRY_VERSION,
} from "../dist/installs.js";
import { normalizePath, pathKey } from "../dist/paths.js";

async function fresh() {
  const root = await tempDir();
  const home = path.join(root, "home");
  return { root, home };
}

function entry(overrides = {}) {
  return {
    registeredAt: "2026-01-01T00:00:00.000Z",
    lastUpdatedAt: "2026-01-02T00:00:00.000Z",
    cliVersion: "0.1.0",
    ...overrides,
  };
}

/** 合法 AINDops 仓库 + 伪装成 linked worktree（.git 为文件且 gitdir 含 commondir） */
async function makeWorktreeSource(root, name) {
  const dir = path.join(root, name);
  await makeFakeRepo(dir);
  const gitdir = path.join(root, "git", name);
  await fs.mkdir(gitdir, { recursive: true });
  await fs.writeFile(path.join(gitdir, "commondir"), "../..", "utf8");
  await fs.writeFile(path.join(dir, ".git"), `gitdir: ${gitdir.replace(/\\/g, "/")}\n`, "utf8");
  return dir;
}

test("登记表缺失 = 空登记，不创建目录，版本为 null", async () => {
  const { root, home } = await fresh();
  const result = await readRegistryModule(home);
  assert.equal(result.exists, false);
  assert.equal(result.fileVersion, null);
  assert.deepEqual(result.registry.installs, []);
  assert.equal(result.registry.source.repoRoot, null);
  await assert.rejects(fs.access(home));
  await cleanup(root);
});

test("v2 合法空登记与条目；未知字段被忽略", async () => {
  const { root, home } = await fresh();
  await writeRegistry(home, { version: 2, source: { repoRoot: null }, installs: [] });
  let result = await readRegistryModule(home);
  assert.equal(result.fileVersion, 2);
  assert.deepEqual(result.registry.installs, []);

  const project = path.join(root, "proj");
  await fs.mkdir(project, { recursive: true });
  await writeRegistry(home, {
    version: 2,
    source: { repoRoot: null },
    installs: [{ path: project, ...entry(), extra: "ignored" }],
  });
  result = await readRegistryModule(home);
  assert.equal(result.registry.installs.length, 1);
  assert.equal(result.registry.installs[0].extra, undefined);
  assert.equal("repoRoot" in result.registry.installs[0], false);
  await cleanup(root);
});

test("非法 JSON / 非法版本 / 非法条目报错", async () => {
  const { root, home } = await fresh();
  await writeRegistry(home, { version: 2, source: { repoRoot: null }, installs: [] });

  await fs.writeFile(path.join(home, "installs.json"), "{broken", "utf8");
  await assert.rejects(readRegistryModule(home), RegistryError);

  await fs.writeFile(
    path.join(home, "installs.json"),
    JSON.stringify({ version: 3, source: { repoRoot: null }, installs: [] }),
    "utf8",
  );
  await assert.rejects(readRegistryModule(home), /版本不受支持/);

  await fs.writeFile(
    path.join(home, "installs.json"),
    JSON.stringify({ version: 2, source: { repoRoot: null }, installs: [{ path: "x" }] }),
    "utf8",
  );
  await assert.rejects(readRegistryModule(home), /条目非法/);

  await fs.writeFile(
    path.join(home, "installs.json"),
    JSON.stringify({ version: 2, installs: [] }),
    "utf8",
  );
  await assert.rejects(readRegistryModule(home), /source 应为对象/);
  await cleanup(root);
});

test("v1 归一化：source 取第一条有效且非 worktree 的 repoRoot", async () => {
  const { root, home } = await fresh();
  const worktree = await makeWorktreeSource(root, "repo-worktree");
  const stable = await makeFakeRepo(path.join(root, "repo-stable"));
  const project = path.join(root, "proj");
  await fs.mkdir(project, { recursive: true });

  await writeRegistry(home, {
    version: 1,
    installs: [{ path: project, repoRoot: worktree, ...entry() }],
  });
  let result = await readRegistryModule(home);
  assert.equal(result.fileVersion, 1);
  assert.equal(result.registry.source.repoRoot, null, "worktree 不能被选为全局源");
  assert.equal(result.registry.installs[0].repoRoot, undefined);

  await writeRegistry(home, {
    version: 1,
    installs: [
      { path: project, repoRoot: worktree, ...entry() },
      { path: path.join(root, "b"), repoRoot: stable, ...entry() },
    ],
  });
  result = await readRegistryModule(home);
  assert.equal(result.registry.source.repoRoot, await normalizePath(stable));
  assert.equal(result.legacyRepoRoots[pathKey(await normalizePath(project))], await normalizePath(worktree));
  await cleanup(root);
});

test("v1 无有效源时 source 为 null", async () => {
  const { root, home } = await fresh();
  const project = path.join(root, "proj");
  await fs.mkdir(project, { recursive: true });
  await writeRegistry(home, {
    version: 1,
    installs: [{ path: project, repoRoot: path.join(root, "not-a-repo"), ...entry() }],
  });
  const result = await readRegistryModule(home);
  assert.equal(result.registry.source.repoRoot, null);
  await cleanup(root);
});

test("upsert 新增并保留 registeredAt，刷新 lastUpdatedAt / cliVersion，写 v2", async () => {
  const { root, home } = await fresh();
  const project = path.join(root, "proj");
  await fs.mkdir(project, { recursive: true });

  const first = await upsert({ path: project, at: "2026-01-01T00:00:00.000Z", cliVersion: "0.1.0" }, home);
  assert.equal(first.added, true);
  assert.equal(first.record.registeredAt, "2026-01-01T00:00:00.000Z");

  const second = await upsert({ path: project, at: "2026-02-01T00:00:00.000Z", cliVersion: "0.2.0" }, home);
  assert.equal(second.added, false);
  assert.equal(second.record.registeredAt, "2026-01-01T00:00:00.000Z");
  assert.equal(second.record.lastUpdatedAt, "2026-02-01T00:00:00.000Z");
  assert.equal(second.record.cliVersion, "0.2.0");

  const raw = await readRegistry(home);
  assert.equal(raw.version, 2);
  assert.equal(REGISTRY_VERSION, 2);
  assert.equal(LEGACY_REGISTRY_VERSION, 1);
  assert.equal("repoRoot" in raw.installs[0], false);
  await cleanup(root);
});

test("全局源写入三态：none / seed / pin", async () => {
  const { root, home } = await fresh();
  const project = path.join(root, "proj");
  const repoA = path.join(root, "repo-a");
  const repoB = path.join(root, "repo-b");
  for (const dir of [project, repoA, repoB]) await fs.mkdir(dir, { recursive: true });

  await upsert({ path: project, source: { mode: "none" } }, home);
  assert.equal((await readRegistry(home)).source.repoRoot, null, "none 不写源");

  await upsert({ path: project, source: { mode: "seed", repoRoot: repoA } }, home);
  assert.equal((await readRegistry(home)).source.repoRoot, await normalizePath(repoA));

  await upsert({ path: project, source: { mode: "seed", repoRoot: repoB } }, home);
  assert.equal(
    (await readRegistry(home)).source.repoRoot,
    await normalizePath(repoA),
    "seed 非空源不覆盖",
  );

  await upsert({ path: project, source: { mode: "pin", repoRoot: repoB } }, home);
  assert.equal((await readRegistry(home)).source.repoRoot, await normalizePath(repoB), "pin 覆盖");
  await cleanup(root);
});

test("touch / updateExistingOnly 只更新已有项，并支持源意图", async () => {
  const { root, home } = await fresh();
  const project = path.join(root, "proj");
  const repo = path.join(root, "repo");
  await fs.mkdir(project, { recursive: true });
  await fs.mkdir(repo, { recursive: true });

  assert.equal(await touch(project, {}, home), false);
  await assert.rejects(fs.access(path.join(home, "installs.json")));

  await upsert({ path: project, at: "2026-01-01T00:00:00.000Z" }, home);
  assert.equal(
    await updateExistingOnly(
      project,
      { at: "2026-03-01T00:00:00.000Z", cliVersion: "9.9.9", source: { mode: "pin", repoRoot: repo } },
      home,
    ),
    true,
  );
  const registry = await readRegistry(home);
  assert.equal(registry.installs[0].lastUpdatedAt, "2026-03-01T00:00:00.000Z");
  assert.equal(registry.installs[0].cliVersion, "9.9.9");
  assert.equal(registry.source.repoRoot, await normalizePath(repo));
  await cleanup(root);
});

test("remove 支持多项单次写、未匹配路径且不删项目文件", async () => {
  const { root, home } = await fresh();
  const projects = ["a", "b", "c"].map((name) => path.join(root, name));
  for (const project of projects) await fs.mkdir(project, { recursive: true });
  for (const project of projects.slice(0, 2)) {
    await upsert({ path: project }, home);
  }
  await fs.writeFile(path.join(projects[0], "keep.txt"), "keep", "utf8");

  const fsp = (await import("node:fs")).promises;
  const original = fsp.rename;
  let writes = 0;
  fsp.rename = async (...args) => {
    writes++;
    return original(...args);
  };
  let result;
  try {
    result = await remove([projects[0], projects[2]], home);
  } finally {
    fsp.rename = original;
  }
  assert.equal(writes, 1, "批量移除只产生一次写");
  assert.deepEqual(result.removed, [await normalizePath(projects[0])]);
  assert.deepEqual(result.notFound, [await normalizePath(projects[2])]);
  assert.equal(await fs.readFile(path.join(projects[0], "keep.txt"), "utf8"), "keep");
  assert.equal((await readRegistry(home)).installs.length, 1);
  await cleanup(root);
});

test("remove 未匹配时不创建登记表", async () => {
  const { root, home } = await fresh();
  const result = await remove([path.join(root, "missing")], home);
  assert.deepEqual(result.removed, []);
  assert.equal(result.notFound.length, 1);
  await assert.rejects(fs.access(path.join(home, "installs.json")));
  await cleanup(root);
});

test("重复项按 lastUpdatedAt 保留较新者并警告", async () => {
  const { root, home } = await fresh();
  const project = path.join(root, "proj");
  await fs.mkdir(project, { recursive: true });
  await writeRegistry(home, {
    version: 2,
    source: { repoRoot: null },
    installs: [
      { path: project, ...entry({ lastUpdatedAt: "2026-01-01T00:00:00.000Z", cliVersion: "0.1.0" }) },
      { path: project, ...entry({ lastUpdatedAt: "2026-02-01T00:00:00.000Z", cliVersion: "0.2.0" }) },
    ],
  });
  const result = await readRegistryModule(home);
  assert.equal(result.registry.installs.length, 1);
  assert.equal(result.registry.installs[0].cliVersion, "0.2.0");
  assert.equal(result.warnings.length, 1);
  await cleanup(root);
});

test("路径规范化：相对路径转绝对、大小写比较键", async () => {
  const { root, home } = await fresh();
  const project = path.join(root, "proj");
  await fs.mkdir(project, { recursive: true });
  const previous = process.cwd();
  process.chdir(root);
  try {
    const record = await upsert({ path: "proj" }, home);
    assert.equal(record.record.path, await normalizePath(project));
    assert.ok(record.record.path.includes("/"));
  } finally {
    process.chdir(previous);
  }
  if (process.platform === "win32") {
    assert.equal(pathKey("C:/Foo/Bar"), pathKey("c:/foo/bar"));
  } else {
    assert.notEqual(pathKey("/Foo/Bar"), pathKey("/foo/bar"));
  }
  await cleanup(root);
});

test("AINDOPS_HOME 覆盖登记位置", async () => {
  const { root, home } = await fresh();
  const previous = process.env.AINDOPS_HOME;
  process.env.AINDOPS_HOME = home;
  try {
    assert.equal(await normalizePath(resolveAndopsHome()), await normalizePath(home));
    assert.equal(registryPath(), `${await normalizePath(home)}/installs.json`);
  } finally {
    if (previous === undefined) delete process.env.AINDOPS_HOME;
    else process.env.AINDOPS_HOME = previous;
  }
  await cleanup(root);
});

test("旧名 ANDOPS_HOME 兼容读：新名缺省时回退生效（告警）", async () => {
  const { root, home } = await fresh();
  const prevNew = process.env.AINDOPS_HOME;
  const prevLegacy = process.env.ANDOPS_HOME;
  delete process.env.AINDOPS_HOME;
  process.env.ANDOPS_HOME = home;
  try {
    assert.equal(await normalizePath(resolveAndopsHome()), await normalizePath(home));
  } finally {
    if (prevNew === undefined) delete process.env.AINDOPS_HOME;
    else process.env.AINDOPS_HOME = prevNew;
    if (prevLegacy === undefined) delete process.env.ANDOPS_HOME;
    else process.env.ANDOPS_HOME = prevLegacy;
  }
  await cleanup(root);
});

test("并发 upsert 不丢项", async () => {
  const { root, home } = await fresh();
  const a = path.join(root, "a");
  const b = path.join(root, "b");
  await fs.mkdir(a, { recursive: true });
  await fs.mkdir(b, { recursive: true });
  await Promise.all([upsert({ path: a }, home), upsert({ path: b }, home)]);
  const registry = await readRegistry(home);
  assert.equal(registry.installs.length, 2);
  await cleanup(root);
});

test("stale lock 自动回收", async () => {
  const { root, home } = await fresh();
  await fs.mkdir(home, { recursive: true });
  const lock = path.join(home, "installs.lock");
  await fs.writeFile(lock, "stale", "utf8");
  const old = new Date(Date.now() - 20 * 60 * 1000);
  await fs.utimes(lock, old, old);
  const project = path.join(root, "proj");
  await fs.mkdir(project, { recursive: true });
  await upsert({ path: project }, home);
  const registry = await readRegistry(home);
  assert.equal(registry.installs.length, 1);
  await cleanup(root);
});

test("原子写失败不留下临时文件", async () => {
  const fsp = (await import("node:fs")).promises;
  const original = fsp.rename;
  const { root, home } = await fresh();
  const project = path.join(root, "proj");
  await fs.mkdir(project, { recursive: true });
  fsp.rename = async () => {
    const error = new Error("rename boom");
    error.code = "EIO";
    throw error;
  };
  try {
    await assert.rejects(upsert({ path: project }, home));
  } finally {
    fsp.rename = original;
  }
  const files = await fs.readdir(home);
  assert.equal(files.some((file) => file.endsWith(".tmp")), false);
  await cleanup(root);
});

test("preflight 创建目录并可写", async () => {
  const { root, home } = await fresh();
  await preflightRegistry(home);
  const stat = await fs.stat(home);
  assert.ok(stat.isDirectory());
  await cleanup(root);
});

test("findInstall 按规范化路径查找", async () => {
  const { root, home } = await fresh();
  const project = path.join(root, "proj");
  await fs.mkdir(project, { recursive: true });
  const record = await upsert({ path: project }, home);
  const { registry } = await readRegistryModule(home);
  assert.equal((await findInstall(registry, project))?.path, record.record.path);
  assert.equal(await findInstall(registry, path.join(root, "other")), null);
  await cleanup(root);
});
