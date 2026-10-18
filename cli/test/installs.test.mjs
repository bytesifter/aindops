import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as path from "node:path";
import { tempDir, cleanup, readRegistry, writeRegistry } from "./helpers.mjs";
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
} from "../dist/installs.js";
import { normalizePath, pathKey } from "../dist/paths.js";

async function fresh() {
  const root = await tempDir();
  const home = path.join(root, "home");
  return { root, home };
}

test("登记表缺失 = 空登记，且不创建目录", async () => {
  const { root, home } = await fresh();
  const result = await readRegistryModule(home);
  assert.equal(result.exists, false);
  assert.deepEqual(result.registry.installs, []);
  await assert.rejects(fs.access(home));
  await cleanup(root);
});

test("合法空登记与合法条目", async () => {
  const { root, home } = await fresh();
  await writeRegistry(home, { version: 1, installs: [] });
  let result = await readRegistryModule(home);
  assert.equal(result.exists, true);
  assert.deepEqual(result.registry.installs, []);

  const project = path.join(root, "proj");
  await fs.mkdir(project, { recursive: true });
  await writeRegistry(home, {
    version: 1,
    installs: [
      {
        path: project,
        repoRoot: path.join(root, "repo"),
        registeredAt: "2026-01-01T00:00:00.000Z",
        lastUpdatedAt: "2026-01-02T00:00:00.000Z",
        cliVersion: "0.1.0",
        extra: "ignored",
      },
    ],
  });
  result = await readRegistryModule(home);
  assert.equal(result.registry.installs.length, 1);
  assert.equal(result.registry.installs[0].extra, undefined);
  await cleanup(root);
});

test("非法 JSON / 非法版本 / 非法条目报错", async () => {
  const { root, home } = await fresh();
  await writeRegistry(home, { version: 1, installs: [] });

  await fs.writeFile(path.join(home, "installs.json"), "{broken", "utf8");
  await assert.rejects(readRegistryModule(home), RegistryError);

  await fs.writeFile(path.join(home, "installs.json"), JSON.stringify({ version: 2, installs: [] }), "utf8");
  await assert.rejects(readRegistryModule(home), /版本不受支持/);

  await fs.writeFile(
    path.join(home, "installs.json"),
    JSON.stringify({ version: 1, installs: [{ path: "x" }] }),
    "utf8",
  );
  await assert.rejects(readRegistryModule(home), /条目非法/);
  await cleanup(root);
});

test("upsert 新增并保留 registeredAt，刷新 lastUpdatedAt / cliVersion", async () => {
  const { root, home } = await fresh();
  const project = path.join(root, "proj");
  const repo = path.join(root, "repo");
  await fs.mkdir(project, { recursive: true });
  await fs.mkdir(repo, { recursive: true });

  const first = await upsert(
    { path: project, repoRoot: repo, at: "2026-01-01T00:00:00.000Z", cliVersion: "0.1.0" },
    home,
  );
  assert.equal(first.added, true);
  assert.equal(first.record.registeredAt, "2026-01-01T00:00:00.000Z");

  const second = await upsert(
    { path: project, repoRoot: repo, at: "2026-02-01T00:00:00.000Z", cliVersion: "0.2.0" },
    home,
  );
  assert.equal(second.added, false);
  assert.equal(second.record.registeredAt, "2026-01-01T00:00:00.000Z");
  assert.equal(second.record.lastUpdatedAt, "2026-02-01T00:00:00.000Z");
  assert.equal(second.record.cliVersion, "0.2.0");
  await cleanup(root);
});

test("touch / updateExistingOnly 只更新已有项", async () => {
  const { root, home } = await fresh();
  const project = path.join(root, "proj");
  const repo = path.join(root, "repo");
  await fs.mkdir(project, { recursive: true });
  await fs.mkdir(repo, { recursive: true });

  assert.equal(await touch(project, {}, home), false);
  await assert.rejects(fs.access(path.join(home, "installs.json")));

  await upsert({ path: project, repoRoot: repo, at: "2026-01-01T00:00:00.000Z" }, home);
  assert.equal(
    await updateExistingOnly(project, { at: "2026-03-01T00:00:00.000Z", cliVersion: "9.9.9" }, home),
    true,
  );
  const registry = await readRegistry(home);
  assert.equal(registry.installs[0].lastUpdatedAt, "2026-03-01T00:00:00.000Z");
  assert.equal(registry.installs[0].cliVersion, "9.9.9");
  await cleanup(root);
});

test("remove 支持单项 / 多项 / 未知路径且不删项目文件", async () => {
  const { root, home } = await fresh();
  const projects = ["a", "b", "c"].map((name) => path.join(root, name));
  for (const project of projects) await fs.mkdir(project, { recursive: true });
  for (const project of projects.slice(0, 2)) {
    await upsert({ path: project, repoRoot: path.join(root, "repo") }, home);
  }
  await fs.writeFile(path.join(projects[0], "keep.txt"), "keep", "utf8");

  const result = await remove([projects[0], projects[2]], home);
  assert.deepEqual(result.removed, [await normalizePath(projects[0])]);
  assert.deepEqual(result.notFound, [await normalizePath(projects[2])]);
  assert.equal((await fs.readFile(path.join(projects[0], "keep.txt"), "utf8")), "keep");
  const registry = await readRegistry(home);
  assert.equal(registry.installs.length, 1);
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
    version: 1,
    installs: [
      {
        path: project,
        repoRoot: path.join(root, "repo-a"),
        registeredAt: "2026-01-01T00:00:00.000Z",
        lastUpdatedAt: "2026-01-01T00:00:00.000Z",
        cliVersion: "0.1.0",
      },
      {
        path: project,
        repoRoot: path.join(root, "repo-b"),
        registeredAt: "2026-02-01T00:00:00.000Z",
        lastUpdatedAt: "2026-02-01T00:00:00.000Z",
        cliVersion: "0.2.0",
      },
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
    const record = await upsert({ path: "proj", repoRoot: "repo" }, home);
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

test("ANDOPS_HOME 覆盖登记位置", async () => {
  const { root, home } = await fresh();
  const previous = process.env.ANDOPS_HOME;
  process.env.ANDOPS_HOME = home;
  try {
    assert.equal(await normalizePath(resolveAndopsHome()), await normalizePath(home));
    assert.equal(registryPath(), `${await normalizePath(home)}/installs.json`);
  } finally {
    if (previous === undefined) delete process.env.ANDOPS_HOME;
    else process.env.ANDOPS_HOME = previous;
  }
  await cleanup(root);
});

test("并发 upsert 不丢项", async () => {
  const { root, home } = await fresh();
  const a = path.join(root, "a");
  const b = path.join(root, "b");
  await fs.mkdir(a, { recursive: true });
  await fs.mkdir(b, { recursive: true });
  await Promise.all([
    upsert({ path: a, repoRoot: path.join(root, "repo") }, home),
    upsert({ path: b, repoRoot: path.join(root, "repo") }, home),
  ]);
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
  await upsert({ path: project, repoRoot: path.join(root, "repo") }, home);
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
    await assert.rejects(upsert({ path: project, repoRoot: path.join(root, "repo") }, home));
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
  const record = await upsert({ path: project, repoRoot: path.join(root, "repo") }, home);
  const { registry } = await readRegistryModule(home);
  assert.equal((await findInstall(registry, project))?.path, record.record.path);
  assert.equal(await findInstall(registry, path.join(root, "other")), null);
  await cleanup(root);
});
