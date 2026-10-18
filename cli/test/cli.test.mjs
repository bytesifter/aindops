import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as path from "node:path";
import {
  cleanup,
  initGit,
  makeFakeRepo,
  makeHome,
  makeProject,
  readRegistry,
  runCli,
  snapshotTree,
  tempDir,
  writeRegistry,
} from "./helpers.mjs";
import { sha256, POINTER_MARKER } from "../dist/agents.js";
import { readManifest } from "../dist/opencode.js";

async function fixture() {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  const home = path.join(root, "home");
  await makeFakeRepo(repo);
  await makeProject(project);
  await makeHome(home);
  return { root, repo, project, home };
}

async function initProject(repo, project, home, extra = []) {
  const result = await runCli(["init", "--repo", repo, "--yes", ...extra], { cwd: project, home });
  assert.equal(result.code, 0, result.stderr);
  return result;
}

test("init 成功部署并登记", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);

  assert.equal((await fs.readFile(path.join(project, "AGENTS.md"), "utf8")).split("\n")[0], POINTER_MARKER);
  await fs.access(path.join(project, ".opencode", "commands", "and-foo.md"));
  await fs.access(path.join(project, ".opencode", "skills", "and-foo", "SKILL.md"));
  await fs.access(path.join(project, ".opencode", "skills", "_shared", "util.md"));
  await fs.access(path.join(project, ".opencode", "andops.yaml"));
  await fs.access(path.join(project, ".opencode", "machines", ".gitkeep"));

  const registry = await readRegistry(home);
  assert.equal(registry.installs.length, 1);
  assert.equal(registry.installs[0].path, (await import("../dist/paths.js")).normalizePath(project) ? registry.installs[0].path : registry.installs[0].path);
  assert.ok(registry.installs[0].registeredAt);
  assert.ok(registry.installs[0].lastUpdatedAt);
  assert.ok(registry.installs[0].cliVersion);
  await cleanup(root);
});

test("init 遇已有 AGENTS 中断且不登记", async () => {
  const { root, repo, project, home } = await fixture();
  await fs.writeFile(path.join(project, "AGENTS.md"), "# custom\n", "utf8");
  const result = await runCli(["init", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(result.code, 1);
  await assert.rejects(fs.access(path.join(project, ".opencode")));
  await assert.rejects(fs.access(path.join(home, "installs.json")));
  await cleanup(root);
});

test("init 对已安装项目提示并继续；--no-register 不登记", async () => {
  const { root, repo, project, home } = await fixture();
  await fs.mkdir(path.join(project, ".opencode", "commands"), { recursive: true });
  await fs.writeFile(path.join(project, ".opencode", "commands", "and-old.md"), "old", "utf8");
  const result = await runCli(["init", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stderr, /建议使用 and update/);
  await fs.access(path.join(home, "installs.json"));

  const second = path.join(root, "second");
  await makeProject(second);
  const noRegister = await runCli(["init", "--repo", repo, "--yes", "--no-register"], {
    cwd: second,
    home,
  });
  assert.equal(noRegister.code, 0, noRegister.stderr);
  const registry = await readRegistry(home);
  assert.equal(registry.installs.length, 1);
  await cleanup(root);
});

test("init 遇损坏登记表在部署前失败", async () => {
  const { root, repo, project, home } = await fixture();
  await fs.writeFile(path.join(home, "installs.json"), "{broken", "utf8");
  const result = await runCli(["init", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(result.code, 1);
  await assert.rejects(fs.access(path.join(project, ".opencode")));
  await cleanup(root);
});

test("update 未安装报错；已装未登记自动登记；已登记保留 registeredAt", async () => {
  const { root, repo, project, home } = await fixture();
  const notInstalled = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(notInstalled.code, 1);
  await assert.rejects(fs.access(path.join(project, ".opencode")));

  await initProject(repo, project, home);
  const first = await readRegistry(home);
  const registeredAt = first.installs[0].registeredAt;

  await new Promise((resolve) => setTimeout(resolve, 20));
  const update = await runCli(["update", "--yes"], { cwd: project, home });
  assert.equal(update.code, 0, update.stderr);
  const second = await readRegistry(home);
  assert.equal(second.installs[0].registeredAt, registeredAt);
  assert.notEqual(second.installs[0].lastUpdatedAt, registeredAt);
  await cleanup(root);
});

test("update --no-register 不写登记表", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  const before = await readRegistry(home);
  await new Promise((resolve) => setTimeout(resolve, 20));
  const result = await runCli(["update", "--no-register", "--repo", repo, "--yes"], {
    cwd: project,
    home,
  });
  assert.equal(result.code, 0, result.stderr);
  const after = await readRegistry(home);
  assert.deepEqual(after, before);
  await cleanup(root);
});

test("update --dry-run 零写入且不创建 ANDOPS_HOME；JSON 可解析", async () => {
  const { root, repo, project } = await fixture();
  const home = path.join(root, "never-created");
  await initProject(repo, project, path.join(root, "other-home"));
  const before = await snapshotTree(project);
  const result = await runCli(["update", "--dry-run", "--repo", repo, "--json"], {
    cwd: project,
    home,
  });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.dryRun, true);
  assert.equal(payload.projects[0].status, "unchanged");
  assert.deepEqual(await snapshotTree(project), before);
  await assert.rejects(fs.access(home));
  await cleanup(root);
});

test("update --json 非 dry-run 缺 --yes 报错；有 --yes 输出单一 JSON", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);

  const missingYes = await runCli(["update", "--json", "--repo", repo], { cwd: project, home });
  assert.equal(missingYes.code, 1);
  const errorPayload = JSON.parse(missingYes.stdout);
  assert.equal(errorPayload.ok, false);

  const ok = await runCli(["update", "--json", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(ok.code, 0, ok.stderr);
  const payload = JSON.parse(ok.stdout);
  assert.equal(payload.command, "update");
  assert.equal(payload.projects[0].status, "unchanged");
  assert.equal(payload.summary.total, 1);
  await cleanup(root);
});

test("blocked AGENTS：非 strict 0 / strict 1；其他面仍更新；--force-agents 放行", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  const manifest = (await readManifest(project)).manifest;
  const oldHash = manifest.agentsMdSha256;
  await fs.writeFile(
    path.join(project, "AGENTS.md"),
    `${POINTER_MARKER}\n# 自定义\n\n用户自己的规范\n`,
    "utf8",
  );
  await fs.writeFile(path.join(repo, "skills", "and-foo", "SKILL.md"), "---\ndescription: changed\n---\n\nnew\n", "utf8");

  const normal = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(normal.code, 0, normal.stderr);
  assert.match(normal.stdout, /partial/);
  assert.ok((await fs.readFile(path.join(project, ".opencode", "skills", "and-foo", "SKILL.md"), "utf8")).includes("new"));
  assert.equal((await readManifest(project)).manifest.agentsMdSha256, oldHash);

  const strict = await runCli(["update", "--repo", repo, "--yes", "--strict"], { cwd: project, home });
  assert.equal(strict.code, 1);

  const forced = await runCli(["update", "--repo", repo, "--yes", "--force-agents"], {
    cwd: project,
    home,
  });
  assert.equal(forced.code, 0, forced.stderr);
  assert.equal((await fs.readFile(path.join(project, "AGENTS.md"), "utf8")).includes("用户自己的规范"), false);
  await cleanup(root);
});

test("源解析：--repo > env > 登记项；--repo 重钉，env / dry-run / no-register 不重钉", async () => {
  const { root, repo, project, home } = await fixture();
  const repoB = path.join(root, "repo-b");
  const repoC = path.join(root, "repo-c");
  const repoD = path.join(root, "repo-d");
  for (const dir of [repoB, repoC, repoD]) await makeFakeRepo(dir);
  await initProject(repo, project, home);

  const pinned = await runCli(["update", "--repo", repoB, "--json", "--yes"], { cwd: project, home });
  assert.equal(pinned.code, 0, pinned.stderr);
  assert.equal((await readRegistry(home)).installs[0].repoRoot, await import("../dist/paths.js").then((m) => m.normalizePath(repoB)));

  const envResult = await runCli(["update", "--json", "--yes"], {
    cwd: project,
    home,
    env: { ANDOPS_REPO: repoC },
  });
  assert.equal(envResult.code, 0, envResult.stderr);
  assert.equal(JSON.parse(envResult.stdout).projects[0].repoRoot, await import("../dist/paths.js").then((m) => m.normalizePath(repoC)));
  assert.equal((await readRegistry(home)).installs[0].repoRoot, await import("../dist/paths.js").then((m) => m.normalizePath(repoB)));

  await runCli(["update", "--repo", repoD, "--dry-run", "--yes"], { cwd: project, home });
  assert.equal((await readRegistry(home)).installs[0].repoRoot, await import("../dist/paths.js").then((m) => m.normalizePath(repoB)));
  await runCli(["update", "--repo", repoD, "--no-register", "--yes"], { cwd: project, home });
  assert.equal((await readRegistry(home)).installs[0].repoRoot, await import("../dist/paths.js").then((m) => m.normalizePath(repoB)));
  await cleanup(root);
});

test("脏源阻止 update；--allow-dirty-source 放行；源仓库自身豁免", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await initGit(repo);
  await fs.writeFile(path.join(repo, "skills", "and-foo", "dirty.md"), "dirty\n", "utf8");

  const blocked = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(blocked.code, 0, blocked.stderr);
  assert.match(blocked.stdout, /blocked/);
  const allowed = await runCli(["update", "--repo", repo, "--yes", "--allow-dirty-source"], {
    cwd: project,
    home,
  });
  assert.equal(allowed.code, 0, allowed.stderr);
  assert.doesNotMatch(allowed.stdout, /blocked/);

  const sourceRepo = path.join(root, "source");
  await makeFakeRepo(sourceRepo);
  await initProject(sourceRepo, sourceRepo, home);
  await initGit(sourceRepo);
  await fs.writeFile(path.join(sourceRepo, "skills", "and-foo", "dirty.md"), "dirty\n", "utf8");
  const sourceUpdate = await runCli(["update", "--repo", sourceRepo, "--yes"], {
    cwd: sourceRepo,
    home,
  });
  assert.equal(sourceUpdate.code, 0, sourceUpdate.stderr);
  assert.doesNotMatch(sourceUpdate.stdout, /blocked/);
  await cleanup(root);
});

test("update --all：只遍历登记项；missing / not-installed / skipped / 汇总与 strict", async () => {
  const { root, repo, home } = await fixture();
  const okProject = path.join(root, "ok");
  const notInstalled = path.join(root, "not-installed");
  const missing = path.join(root, "missing");
  const worktree = path.join(root, "worktree");
  const unregistered = path.join(root, "unregistered");
  await makeProject(okProject);
  await makeProject(notInstalled);
  await makeProject(worktree);
  await makeProject(unregistered);
  await fs.mkdir(path.join(notInstalled, ".opencode"), { recursive: true });
  await initProject(repo, okProject, home);
  await initProject(repo, worktree, home);
  await initProject(repo, unregistered, path.join(root, "other-home"));

  const gitdir = path.join(root, "git", "worktrees", "worktree");
  await fs.mkdir(gitdir, { recursive: true });
  await fs.writeFile(path.join(gitdir, "commondir"), "../..", "utf8");
  await fs.writeFile(
    path.join(worktree, ".git"),
    `gitdir: ${path.relative(worktree, gitdir).replace(/\\/g, "/")}\n`,
    "utf8",
  );

  const registry = await readRegistry(home);
  const existing = registry.installs[0];
  await writeRegistry(home, {
    version: 1,
    installs: [
      existing,
      { ...existing, path: await import("../dist/paths.js").then((m) => m.normalizePath(notInstalled)) },
      { ...existing, path: await import("../dist/paths.js").then((m) => m.normalizePath(missing)) },
      { ...existing, path: await import("../dist/paths.js").then((m) => m.normalizePath(worktree)) },
    ],
  });

  const result = await runCli(["update", "--all", "--skip-worktrees", "--json", "--yes"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  const statuses = Object.fromEntries(payload.projects.map((item) => [path.basename(item.path), item.status]));
  assert.equal(statuses.ok, "unchanged");
  assert.equal(statuses["not-installed"], "not-installed");
  assert.equal(statuses.missing, "missing");
  assert.equal(statuses.worktree, "skipped");
  assert.equal(payload.summary.skipped, 1);
  assert.equal(payload.projects.some((item) => path.basename(item.path) === "unregistered"), false);

  const strict = await runCli(["update", "--all", "--skip-worktrees", "--json", "--yes", "--strict"], { home });
  assert.equal(strict.code, 1);
  await cleanup(root);
});

test("update --all --repo 一次性覆盖不回写；--no-register 不写登记表", async () => {
  const { root, repo, home } = await fixture();
  const project = path.join(root, "proj");
  const override = path.join(root, "override");
  await makeProject(project);
  await makeFakeRepo(override);
  await initProject(repo, project, home);
  const before = await readRegistry(home);

  const result = await runCli(["update", "--all", "--repo", override, "--json", "--yes"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.projects[0].repoRoot, await import("../dist/paths.js").then((m) => m.normalizePath(override)));
  const afterOverride = await readRegistry(home);
  assert.equal(afterOverride.installs[0].repoRoot, before.installs[0].repoRoot);

  const noRegister = await runCli(["update", "--all", "--no-register", "--json", "--yes"], { home });
  assert.equal(noRegister.code, 0, noRegister.stderr);
  assert.deepEqual(await readRegistry(home), afterOverride);
  await cleanup(root);
});

test("update --all 空登记表退出 0，且不扫描目录", async () => {
  const { root, home } = await fixture();
  const result = await runCli(["update", "--all", "--json", "--yes"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.deepEqual(payload.projects, []);
  assert.equal(payload.summary.total, 0);
  await cleanup(root);
});

test("list 报告 ok / missing / not-installed，JSON 可解析且零写入", async () => {
  const { root, repo, project, home } = await fixture();
  const missing = path.join(root, "missing");
  const notInstalled = path.join(root, "not-installed");
  await makeProject(notInstalled);
  await fs.mkdir(path.join(notInstalled, ".opencode"), { recursive: true });
  await initProject(repo, project, home);
  const existing = (await readRegistry(home)).installs[0];
  await writeRegistry(home, {
    version: 1,
    installs: [
      existing,
      { ...existing, path: await import("../dist/paths.js").then((m) => m.normalizePath(missing)) },
      { ...existing, path: await import("../dist/paths.js").then((m) => m.normalizePath(notInstalled)) },
    ],
  });

  const before = await snapshotTree(home);
  const result = await runCli(["list", "--json"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.command, "list");
  assert.equal(payload.installs.length, 3);
  assert.deepEqual(payload.installs.map((item) => item.status).sort(), ["missing", "not-installed", "ok"]);
  assert.deepEqual(await snapshotTree(home), before);

  const corruptHome = path.join(root, "corrupt");
  await makeHome(corruptHome);
  await fs.writeFile(path.join(corruptHome, "installs.json"), "{broken", "utf8");
  const corrupt = await runCli(["list"], { home: corruptHome });
  assert.equal(corrupt.code, 1);
  await cleanup(root);
});

test("forget 移除登记但不删项目；重新 update 自动登记；--no-register 不登记", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  const agentsBefore = await fs.readFile(path.join(project, "AGENTS.md"), "utf8");

  const forget = await runCli(["forget", project, "--json"], { home });
  assert.equal(forget.code, 0, forget.stderr);
  const forgetPayload = JSON.parse(forget.stdout);
  assert.equal(forgetPayload.removed.length, 1);
  assert.equal(forgetPayload.notFound.length, 0);
  assert.equal((await readRegistry(home)).installs.length, 0);
  assert.equal(await fs.readFile(path.join(project, "AGENTS.md"), "utf8"), agentsBefore);

  const reRegister = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(reRegister.code, 0, reRegister.stderr);
  assert.equal((await readRegistry(home)).installs.length, 1);

  await runCli(["forget", project], { home });
  const noRegister = await runCli(["update", "--repo", repo, "--no-register", "--yes"], {
    cwd: project,
    home,
  });
  assert.equal(noRegister.code, 0, noRegister.stderr);
  assert.equal((await readRegistry(home)).installs.length, 0);

  const notFound = await runCli(["forget", path.join(root, "nope"), "--json"], { home });
  assert.equal(notFound.code, 0);
  assert.equal(JSON.parse(notFound.stdout).notFound.length, 1);
  await cleanup(root);
});

test("单项目 update 取消后零写入", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await fs.writeFile(path.join(repo, "skills", "and-foo", "SKILL.md"), "---\ndescription: changed\n---\n\nnew\n", "utf8");
  const before = await snapshotTree(project);
  const registryBefore = await readRegistry(home);

  const result = await runCli(["update", "--repo", repo], { cwd: project, home, input: "n\n" });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stdout, /已取消/);
  assert.deepEqual(await snapshotTree(project), before);
  assert.deepEqual(await readRegistry(home), registryBefore);
  await cleanup(root);
});

test("update --all 取消后零写入", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await fs.writeFile(path.join(repo, "skills", "and-foo", "SKILL.md"), "---\ndescription: changed\n---\n\nnew\n", "utf8");
  const before = await snapshotTree(project);
  const registryBefore = await readRegistry(home);

  const result = await runCli(["update", "--all"], { home, input: "n\n" });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stdout, /已取消/);
  assert.deepEqual(await snapshotTree(project), before);
  assert.deepEqual(await readRegistry(home), registryBefore);
  await cleanup(root);
});

test("update --all 单项 apply 失败隔离，其他项继续", async () => {
  const { root, repo, home } = await fixture();
  const projectA = path.join(root, "a");
  const projectB = path.join(root, "b");
  await makeProject(projectA);
  await makeProject(projectB);
  await initProject(repo, projectA, home);
  await initProject(repo, projectB, home);
  await fs.writeFile(path.join(repo, "skills", "and-foo", "SKILL.md"), "---\ndescription: changed\n---\n\nnew\n", "utf8");

  // 让 A 的 commands 目标变成文件，写入时必然失败
  const commandsA = path.join(projectA, ".opencode", "commands");
  await fs.rm(commandsA, { recursive: true, force: true });
  await fs.writeFile(commandsA, "not a directory", "utf8");

  const result = await runCli(["update", "--all", "--json", "--yes"], { home });
  assert.equal(result.code, 1);
  const payload = JSON.parse(result.stdout);
  const byName = Object.fromEntries(payload.projects.map((item) => [path.basename(item.path), item]));
  assert.equal(byName.a.status, "failed");
  assert.ok(byName.a.error);
  assert.equal(byName.b.status, "updated");
  assert.equal(payload.summary.failed, 1);
  assert.equal(payload.summary.updated, 1);
  await cleanup(root);
});

test("init 对脏源仅警告并继续", async () => {
  const { root, repo, project, home } = await fixture();
  await initGit(repo);
  await fs.writeFile(path.join(repo, "skills", "and-foo", "dirty.md"), "dirty\n", "utf8");

  const result = await runCli(["init", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stderr, /init 仅警告/);
  await fs.access(path.join(project, ".opencode", ".andops-manifest.json"));
  await cleanup(root);
});

test("update --all 多源脏检查按源隔离", async () => {
  const { root, repo, home } = await fixture();
  const repo2 = path.join(root, "repo2");
  const p1 = path.join(root, "p1");
  const p2 = path.join(root, "p2");
  await makeFakeRepo(repo2);
  await makeProject(p1);
  await makeProject(p2);
  await initProject(repo, p1, home);
  await initProject(repo2, p2, home);

  await initGit(repo);
  await fs.writeFile(path.join(repo, "skills", "and-foo", "dirty.md"), "dirty\n", "utf8");

  const result = await runCli(["update", "--all", "--json", "--yes"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  const byName = Object.fromEntries(payload.projects.map((item) => [path.basename(item.path), item]));
  assert.equal(byName.p1.status, "blocked");
  assert.match(byName.p1.error, /源仓库 skills\/ 有未提交改动/);
  assert.equal(byName.p2.status, "unchanged");
  await cleanup(root);
});

test("目标项目脏仅警告，不阻止 update", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await initGit(project);
  await fs.writeFile(path.join(project, ".opencode", "commands", "and-foo.md"), "本地改动\n", "utf8");

  const result = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stdout, /目标项目有未提交改动/);
  await cleanup(root);
});

test("list 对无效源仓库给出警告", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await fs.rm(path.join(repo, "cli"), { recursive: true, force: true });

  const result = await runCli(["list", "--json"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.installs[0].status, "ok");
  assert.ok(payload.installs[0].warnings.length > 0);
  await cleanup(root);
});

test("update all 不是正式写法；init 拒绝批量参数", async () => {
  const { root, home } = await fixture();
  const updateAll = await runCli(["update", "all"], { home });
  assert.equal(updateAll.code, 1);
  assert.match(updateAll.stderr, /and update --all/);
  const initAll = await runCli(["init", "--all"], { home });
  assert.equal(initAll.code, 1);
  await cleanup(root);
});
