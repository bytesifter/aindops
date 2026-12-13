import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as path from "node:path";
import {cleanup,
  initGit,
  makeFakeRepo,
  makeHome,
  makeProject,
  readRegistry,
  runCli,
  snapshotTree,
  tempDir,
  writeRegistry, assertCode } from "./helpers.mjs";
import { sha256, POINTER_MARKER } from "../dist/agents.js";
import { readManifest } from "../dist/opencode.js";
import { normalizePath } from "../dist/paths.js";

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

async function initProject(repo, project, home, extra = [], env = {}) {
  const targetArgs = extra.includes("--target") ? [] : ["--target", "opencode"];
  const result = await runCli(["init", "--repo", repo, "--yes", ...targetArgs, ...extra], {
    cwd: project,
    home,
    env,
  });
  assert.equal(result.code, 0, result.stderr);
  return result;
}

function entry(projectPath, overrides = {}) {
  return {
    path: projectPath,
    registeredAt: "2026-01-01T00:00:00.000Z",
    lastUpdatedAt: "2026-01-02T00:00:00.000Z",
    cliVersion: "0.1.0",
    ...overrides,
  };
}

async function writeV2(home, repoRoot, entries) {
  await writeRegistry(home, { version: 2, source: { repoRoot }, installs: entries });
}

/** 把目录标记为 linked worktree：.git 为文件，gitdir 下含 commondir */
async function markAsWorktree(dir, gitdir) {
  await fs.mkdir(gitdir, { recursive: true });
  await fs.writeFile(path.join(gitdir, "commondir"), "../..", "utf8");
  await fs.writeFile(path.join(dir, ".git"), `gitdir: ${gitdir.replace(/\\/g, "/")}\n`, "utf8");
}

/** 合法的 AINDops 仓库 + linked worktree 标记（用于源门禁） */
async function makeWorktreeSource(root, name) {
  const dir = path.join(root, name);
  await makeFakeRepo(dir);
  await markAsWorktree(dir, path.join(root, "git", name));
  return dir;
}

test("init 成功部署并登记，空源时种下全局源", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);

  assert.equal((await fs.readFile(path.join(project, "AGENTS.md"), "utf8")).split("\n")[0], POINTER_MARKER);
  await fs.access(path.join(project, ".opencode", "commands", "aind-foo.md"));
  await fs.access(path.join(project, ".opencode", "skills", "aind-foo", "SKILL.md"));
  await fs.access(path.join(project, ".opencode", "skills", "_shared", "util.md"));
  await fs.access(path.join(project, ".opencode", "aindops.yaml"));
  await fs.access(path.join(project, ".opencode", "machines", ".gitkeep"));

  const registry = await readRegistry(home);
  assert.equal(registry.version, 2);
  assert.equal(registry.source.repoRoot, await normalizePath(repo));
  assert.equal(registry.installs.length, 1);
  assert.equal(registry.installs[0].path, await normalizePath(project));
  assert.equal("repoRoot" in registry.installs[0], false);
  assert.ok(registry.installs[0].registeredAt);
  assert.ok(registry.installs[0].lastUpdatedAt);
  assert.ok(registry.installs[0].cliVersion);
  await cleanup(root);
});

test("init 用 AINDOPS_REPO 种源；--no-register 不登记也不种源", async () => {
  const { root, repo, home } = await fixture();
  const first = path.join(root, "first");
  await makeProject(first);
  const seeded = await runCli(["init", "--target", "opencode", "--yes"], { cwd: first, home, env: { AINDOPS_REPO: repo } });
  assert.equal(seeded.code, 0, seeded.stderr);
  assert.equal((await readRegistry(home)).source.repoRoot, await normalizePath(repo));

  const otherHome = path.join(root, "home-no-register");
  const second = path.join(root, "second");
  await makeProject(second);
  const noRegister = await runCli(["init", "--target", "opencode", "--no-register", "--yes"], {
    cwd: second,
    home: otherHome,
    env: { AINDOPS_REPO: repo },
  });
  assert.equal(noRegister.code, 0, noRegister.stderr);
  await assert.rejects(fs.access(path.join(otherHome, "installs.json")));
  await cleanup(root);
});

test("init 不覆盖已有全局源，并警告分歧", async () => {
  const { root, repo, home } = await fixture();
  const repoB = await makeFakeRepo(path.join(root, "repo-b"));
  const first = path.join(root, "first");
  const second = path.join(root, "second");
  await makeProject(first);
  await makeProject(second);

  await initProject(repo, first, home);
  const result = await runCli(["init", "--repo", repoB, "--target", "opencode", "--yes"], { cwd: second, home });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stderr, /本机登记源为/);
  assert.equal((await readRegistry(home)).source.repoRoot, await normalizePath(repo));
  assert.equal((await readRegistry(home)).installs.length, 2);
  await cleanup(root);
});

test("init 遇已有 AGENTS 中断且不登记", async () => {
  const { root, repo, project, home } = await fixture();
  await fs.writeFile(path.join(project, "AGENTS.md"), "# custom\n", "utf8");
  const result = await runCli(["init", "--repo", repo, "--target", "opencode", "--yes"], { cwd: project, home });
  assertCode(result, 1);
  await assert.rejects(fs.access(path.join(project, ".opencode")));
  await assert.rejects(fs.access(path.join(home, "installs.json")));
  await cleanup(root);
});

test("init 对已安装项目提示并继续；--no-register 不登记", async () => {
  const { root, repo, project, home } = await fixture();
  await fs.mkdir(path.join(project, ".opencode", "commands"), { recursive: true });
  await fs.writeFile(path.join(project, ".opencode", "commands", "aind-old.md"), "old", "utf8");
  const result = await runCli(["init", "--repo", repo, "--target", "opencode", "--yes"], { cwd: project, home });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stderr, /建议使用 aind update/);
  await fs.access(path.join(home, "installs.json"));

  const second = path.join(root, "second");
  await makeProject(second);
  const noRegister = await runCli(["init", "--repo", repo, "--target", "opencode", "--yes", "--no-register"], {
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
  const result = await runCli(["init", "--repo", repo, "--target", "opencode", "--yes"], { cwd: project, home });
  assertCode(result, 1);
  await assert.rejects(fs.access(path.join(project, ".opencode")));
  await cleanup(root);
});

test("update 未安装报错；已装未登记自动登记；已登记保留 registeredAt", async () => {
  const { root, repo, project, home } = await fixture();
  const notInstalled = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
  assertCode(notInstalled, 1);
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
  assert.equal(second.source.repoRoot, await normalizePath(repo));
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
  assert.deepEqual(await readRegistry(home), before);
  await cleanup(root);
});

test("update --dry-run 零写入且不创建 AINDOPS_HOME；JSON 可解析", async () => {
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
  assertCode(missingYes, 1);
  assert.equal(JSON.parse(missingYes.stdout).ok, false);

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
  await fs.writeFile(path.join(repo, "skills", "aind-foo", "SKILL.md"), "---\ndescription: changed\n---\n\nnew\n", "utf8");

  const normal = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(normal.code, 0, normal.stderr);
  assert.match(normal.stdout, /partial/);
  assert.ok((await fs.readFile(path.join(project, ".opencode", "skills", "aind-foo", "SKILL.md"), "utf8")).includes("new"));
  assert.equal((await readManifest(project)).manifest.agentsMdSha256, oldHash);

  const strict = await runCli(["update", "--repo", repo, "--yes", "--strict"], { cwd: project, home });
  assertCode(strict, 1);

  const forced = await runCli(["update", "--repo", repo, "--yes", "--force-agents"], {
    cwd: project,
    home,
  });
  assert.equal(forced.code, 0, forced.stderr);
  assert.equal((await fs.readFile(path.join(project, "AGENTS.md"), "utf8")).includes("用户自己的规范"), false);
  await cleanup(root);
});

test("源解析：--repo > AINDOPS_REPO > 全局源；--repo 重钉，env / dry-run / no-register 不重钉", async () => {
  const { root, repo, project, home } = await fixture();
  const repoB = await makeFakeRepo(path.join(root, "repo-b"));
  const repoC = await makeFakeRepo(path.join(root, "repo-c"));
  const repoD = await makeFakeRepo(path.join(root, "repo-d"));
  await initProject(repo, project, home);
  assert.equal((await readRegistry(home)).source.repoRoot, await normalizePath(repo));

  const pinned = await runCli(["update", "--repo", repoB, "--json", "--yes"], { cwd: project, home });
  assert.equal(pinned.code, 0, pinned.stderr);
  assert.equal((await readRegistry(home)).source.repoRoot, await normalizePath(repoB));

  const envResult = await runCli(["update", "--json", "--yes"], {
    cwd: project,
    home,
    env: { AINDOPS_REPO: repoC },
  });
  assert.equal(envResult.code, 0, envResult.stderr);
  assert.equal(JSON.parse(envResult.stdout).projects[0].repoRoot, await normalizePath(repoC));
  assert.equal(
    (await readRegistry(home)).source.repoRoot,
    await normalizePath(repoB),
    "AINDOPS_REPO 不重钉",
  );

  await runCli(["update", "--repo", repoD, "--dry-run", "--yes"], { cwd: project, home });
  assert.equal((await readRegistry(home)).source.repoRoot, await normalizePath(repoB));

  await runCli(["update", "--repo", repoD, "--no-register", "--yes"], { cwd: project, home });
  assert.equal((await readRegistry(home)).source.repoRoot, await normalizePath(repoB));
  await cleanup(root);
});

test("脏源阻止 update；--allow-dirty-source 放行；源仓库自身豁免", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await initGit(repo);
  await fs.writeFile(path.join(repo, "skills", "aind-foo", "dirty.md"), "dirty\n", "utf8");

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
  await fs.writeFile(path.join(sourceRepo, "skills", "aind-foo", "dirty.md"), "dirty\n", "utf8");
  const sourceUpdate = await runCli(["update", "--repo", sourceRepo, "--yes"], {
    cwd: sourceRepo,
    home,
  });
  assert.equal(sourceUpdate.code, 0, sourceUpdate.stderr);
  assert.doesNotMatch(sourceUpdate.stdout, /blocked/);
  await cleanup(root);
});

test("update --all：只遍历登记项；missing / not-installed / linked worktree 被清理；strict 不失败", async () => {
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
  await markAsWorktree(worktree, path.join(root, "git", "worktree"));
  const worktreeBefore = await snapshotTree(worktree);

  await writeV2(home, await normalizePath(repo), [
    entry(await normalizePath(okProject)),
    entry(await normalizePath(notInstalled)),
    entry(await normalizePath(missing)),
    entry(await normalizePath(worktree)),
  ]);

  const result = await runCli(["update", "--all", "--json", "--yes", "--strict"], { home });
  assert.equal(result.code, 0, "strict 下 worktree 迁移不计为失败");
  const payload = JSON.parse(result.stdout);
  const statuses = Object.fromEntries(payload.projects.map((item) => [path.basename(item.path), item.status]));
  assert.equal(statuses.ok, "unchanged");
  assert.equal(statuses["not-installed"], "pruned");
  assert.equal(statuses.missing, "pruned");
  assert.equal(statuses.worktree, "pruned");
  assert.equal(payload.summary.pruned, 3);
  assert.equal(payload.summary.skipped, 0);
  assert.equal(payload.summary.missing, 0);
  assert.equal(payload.summary.notInstalled, 0);
  assert.equal(payload.projects.some((item) => path.basename(item.path) === "unregistered"), false);
  assert.deepEqual(
    payload.pruned.sort(),
    [await normalizePath(missing), await normalizePath(notInstalled), await normalizePath(worktree)].sort(),
  );
  assert.deepEqual(payload.pruneCandidates.sort(), payload.pruned.sort());
  assert.deepEqual(await snapshotTree(worktree), worktreeBefore, "worktree 零写入");

  const after = await readRegistry(home);
  assert.equal(after.installs.length, 1, "失效项与 worktree 项已从登记表移除");
  const list = await runCli(["list", "--json"], { home });
  const listed = JSON.parse(list.stdout).installs.map((item) => item.path);
  assert.equal(listed.includes(await normalizePath(worktree)), false);

  const strict = await runCli(["update", "--all", "--json", "--yes", "--strict"], { home });
  assert.equal(strict.code, 0, "pruned 与 skipped 不触发 strict 失败");
  await cleanup(root);
});

test("update --all --include-worktrees 纳入 worktree 并保留登记项", async () => {
  const { root, repo, home } = await fixture();
  const okProject = path.join(root, "ok");
  const worktree = path.join(root, "worktree");
  await makeProject(okProject);
  await makeProject(worktree);
  await initProject(repo, okProject, home);
  await initProject(repo, worktree, home);
  await markAsWorktree(worktree, path.join(root, "git", "worktree"));

  await writeV2(home, await normalizePath(repo), [
    entry(await normalizePath(okProject)),
    entry(await normalizePath(worktree)),
  ]);

  const result = await runCli(["update", "--all", "--include-worktrees", "--json", "--yes"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  const statuses = Object.fromEntries(payload.projects.map((item) => [path.basename(item.path), item.status]));
  assert.equal(statuses.worktree, "unchanged");
  assert.deepEqual(payload.pruned, []);
  assert.equal((await readRegistry(home)).installs.length, 2, "登记项保留");
  await cleanup(root);
});

test("init / update 在 linked worktree 内拒绝且零写入", async () => {
  const { root, repo, project, home } = await fixture();
  const worktree = path.join(root, "worktree");
  await makeProject(worktree);
  await markAsWorktree(worktree, path.join(root, "git", "worktree"));
  const initBefore = await snapshotTree(worktree);
  const init = await runCli(["init", "--repo", repo, "--target", "opencode", "--yes"], { cwd: worktree, home });
  assertCode(init, 1);
  assert.match(init.stderr, /linked worktree/);
  assert.match(init.stderr, /主工作树/);
  assert.deepEqual(await snapshotTree(worktree), initBefore, "init 零写入");
  await assert.rejects(fs.access(path.join(home, "installs.json")));

  await initProject(repo, project, home);
  await markAsWorktree(project, path.join(root, "git", "project"));
  const updateBefore = await snapshotTree(project);
  const update = await runCli(["update", "--yes"], { cwd: project, home });
  assertCode(update, 1);
  assert.match(update.stderr, /linked worktree/);
  assert.match(update.stderr, /主工作树/);
  assert.deepEqual(await snapshotTree(project), updateBefore, "update 零写入");
  await cleanup(root);
});

test("update --all --dry-run 默认跳过 worktree：零写入并报告候选与原因", async () => {
  const { root, repo, home } = await fixture();
  const okProject = path.join(root, "ok");
  const worktree = path.join(root, "worktree");
  await makeProject(okProject);
  await makeProject(worktree);
  await initProject(repo, okProject, home);
  await initProject(repo, worktree, home);
  await markAsWorktree(worktree, path.join(root, "git", "worktree"));
  await writeV2(home, await normalizePath(repo), [
    entry(await normalizePath(okProject)),
    entry(await normalizePath(worktree)),
  ]);
  const registryBefore = await readRegistry(home);
  const worktreeBefore = await snapshotTree(worktree);

  const json = await runCli(["update", "--all", "--dry-run", "--json"], { home });
  assert.equal(json.code, 0, json.stderr);
  const payload = JSON.parse(json.stdout);
  const wtPath = await normalizePath(worktree);
  const item = payload.projects.find((project) => project.path === wtPath);
  assert.equal(item.status, "skipped");
  assert.ok(item.warnings.some((warning) => /linked worktree/.test(warning)), "JSON 含跳过原因");
  assert.equal(payload.summary.skipped, 1);
  assert.ok(payload.pruneCandidates.includes(wtPath));
  assert.deepEqual(await readRegistry(home), registryBefore, "dry-run 不写登记表");
  assert.deepEqual(await snapshotTree(worktree), worktreeBefore, "dry-run 不写 worktree");

  const text = await runCli(["update", "--all", "--dry-run"], { home });
  assert.equal(text.code, 0, text.stderr);
  assert.match(text.stdout, /linked worktree/);
  assert.match(text.stdout, /项将清理/);
  await cleanup(root);
});

test("update --all worktree 迁移幂等：第二次不再产生候选", async () => {
  const { root, repo, home } = await fixture();
  const okProject = path.join(root, "ok");
  const worktree = path.join(root, "worktree");
  await makeProject(okProject);
  await makeProject(worktree);
  await initProject(repo, okProject, home);
  await initProject(repo, worktree, home);
  await markAsWorktree(worktree, path.join(root, "git", "worktree"));
  await writeV2(home, await normalizePath(repo), [
    entry(await normalizePath(okProject)),
    entry(await normalizePath(worktree)),
  ]);

  const first = await runCli(["update", "--all", "--json", "--yes"], { home });
  assert.equal(first.code, 0, first.stderr);
  assert.equal((await readRegistry(home)).installs.length, 1);

  const second = await runCli(["update", "--all", "--json", "--yes"], { home });
  assert.equal(second.code, 0, second.stderr);
  const payload = JSON.parse(second.stdout);
  assert.deepEqual(payload.pruneCandidates, []);
  assert.equal((await readRegistry(home)).installs.length, 1, "规模稳定");
  await cleanup(root);
});

test("update --all --no-register 不清理失效项", async () => {
  const { root, repo, home } = await fixture();
  const okProject = path.join(root, "ok");
  const missing = path.join(root, "missing");
  await makeProject(okProject);
  await initProject(repo, okProject, home);
  await writeV2(home, await normalizePath(repo), [
    entry(await normalizePath(okProject)),
    entry(await normalizePath(missing)),
  ]);

  const before = await readRegistry(home);
  const result = await runCli(["update", "--all", "--no-register", "--json", "--yes"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.deepEqual(payload.pruned, []);
  assert.equal(payload.summary.missing, 1);
  assert.deepEqual(await readRegistry(home), before);
  await cleanup(root);
});

test("update --all --dry-run 不清理，只报告候选", async () => {
  const { root, repo, home } = await fixture();
  const okProject = path.join(root, "ok");
  const missing = path.join(root, "missing");
  await makeProject(okProject);
  await initProject(repo, okProject, home);
  await writeV2(home, await normalizePath(repo), [
    entry(await normalizePath(okProject)),
    entry(await normalizePath(missing)),
  ]);

  const before = await readRegistry(home);
  const result = await runCli(["update", "--all", "--dry-run", "--json"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.deepEqual(payload.pruned, []);
  assert.deepEqual(payload.pruneCandidates, [await normalizePath(missing)]);
  assert.deepEqual(await readRegistry(home), before);
  await cleanup(root);
});

test("update --all --repo 一次性覆盖不回写；--no-register 不写登记表", async () => {
  const { root, repo, home } = await fixture();
  const project = path.join(root, "proj");
  const override = await makeFakeRepo(path.join(root, "override"));
  await makeProject(project);
  await initProject(repo, project, home);
  const before = await readRegistry(home);

  const result = await runCli(["update", "--all", "--repo", override, "--json", "--yes"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.projects[0].repoRoot, await normalizePath(override));
  const afterOverride = await readRegistry(home);
  assert.equal(afterOverride.source.repoRoot, before.source.repoRoot, "--all --repo 不回写全局源");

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

test("update --all 全局源无效且未覆盖时整批报错", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await fs.rm(path.join(repo, "cli"), { recursive: true, force: true });

  const result = await runCli(["update", "--all", "--json", "--yes"], { home });
  assertCode(result, 1);
  assert.match(result.stderr, /不是有效的 AINDops 仓库/);
  assert.equal((await readRegistry(home)).installs.length, 1, "报错前不清理任何项");
  await cleanup(root);
});

test("全局源失效且未覆盖时单项目报错", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await fs.rm(path.join(repo, "cli"), { recursive: true, force: true });
  const result = await runCli(["update", "--yes"], { cwd: project, home });
  assertCode(result, 1);
  assert.match(result.stderr, /不是有效的 AINDops 仓库/);
  await cleanup(root);
});

test("清理写入失败时不开始 apply 并退出 1", async () => {
  const { root, repo, home } = await fixture();
  const project = path.join(root, "proj");
  const missing = path.join(root, "missing");
  await makeProject(project);
  await initProject(repo, project, home);
  await writeV2(home, await normalizePath(repo), [
    entry(await normalizePath(project)),
    entry(await normalizePath(missing)),
  ]);
  // 让 clean-up 的登记表写入失败：占住锁（10 分钟内不会被视为 stale）
  await fs.writeFile(path.join(home, "installs.lock"), JSON.stringify({ pid: 0 }), "utf8");
  const before = await snapshotTree(project);

  const result = await runCli(["update", "--all", "--json", "--yes"], { home });
  assertCode(result, 1);
  assert.match(result.stderr, /安装登记表被占用|清理失效登记失败/);
  assert.deepEqual(await snapshotTree(project), before, "清理失败时未开始任何 apply");
  await cleanup(root);
});

test("AINDOPS_HOME 不可写时在部署前失败", async () => {
  const { root, repo, project } = await fixture();
  const blocker = path.join(root, "blocker");
  await fs.writeFile(blocker, "not a directory", "utf8");
  const home = path.join(blocker, "home");
  const result = await runCli(["update", "--all", "--yes"], { home });
  assertCode(result, 1);
  assert.match(result.stderr, /不可写/);
  assert.deepEqual(await snapshotTree(project), await snapshotTree(project));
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
  await fs.writeFile(path.join(repo, "skills", "aind-foo", "SKILL.md"), "---\ndescription: changed\n---\n\nnew\n", "utf8");

  // 让 A 的 commands 目标变成文件，写入时必然失败
  const commandsA = path.join(projectA, ".opencode", "commands");
  await fs.rm(commandsA, { recursive: true, force: true });
  await fs.writeFile(commandsA, "not a directory", "utf8");

  const result = await runCli(["update", "--all", "--json", "--yes"], { home });
  assertCode(result, 1);
  const payload = JSON.parse(result.stdout);
  const byName = Object.fromEntries(payload.projects.map((item) => [path.basename(item.path), item]));
  assert.equal(byName.a.status, "failed");
  assert.ok(byName.a.error);
  assert.equal(byName.b.status, "updated");
  assert.equal(payload.summary.failed, 1);
  assert.equal(payload.summary.updated, 1);
  await cleanup(root);
});

test("update --all 全局源脏时全部 blocked；--allow-dirty-source 放行", async () => {
  const { root, repo, home } = await fixture();
  const p1 = path.join(root, "p1");
  const p2 = path.join(root, "p2");
  await makeProject(p1);
  await makeProject(p2);
  await initProject(repo, p1, home);
  await initProject(repo, p2, home);

  await initGit(repo);
  await fs.writeFile(path.join(repo, "skills", "aind-foo", "dirty.md"), "dirty\n", "utf8");

  const blocked = await runCli(["update", "--all", "--json", "--yes"], { home });
  assert.equal(blocked.code, 0, blocked.stderr);
  const payload = JSON.parse(blocked.stdout);
  assert.deepEqual(payload.projects.map((item) => item.status).sort(), ["blocked", "blocked"]);

  const allowed = await runCli(["update", "--all", "--json", "--yes", "--allow-dirty-source"], { home });
  assert.equal(allowed.code, 0, allowed.stderr);
  assert.equal(JSON.parse(allowed.stdout).summary.blocked, 0);
  await cleanup(root);
});

test("list 报告 ok / missing / not-installed，JSON 可解析且零写入", async () => {
  const { root, repo, project, home } = await fixture();
  const missing = path.join(root, "missing");
  const notInstalled = path.join(root, "not-installed");
  await makeProject(notInstalled);
  await fs.mkdir(path.join(notInstalled, ".opencode"), { recursive: true });
  await initProject(repo, project, home);
  await writeV2(home, await normalizePath(repo), [
    entry(await normalizePath(project)),
    entry(await normalizePath(missing)),
    entry(await normalizePath(notInstalled)),
  ]);

  const before = await snapshotTree(home);
  const result = await runCli(["list", "--json"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.command, "list");
  assert.equal(payload.version, 2);
  assert.equal(payload.source.repoRoot, await normalizePath(repo));
  assert.equal(payload.installs.length, 3);
  assert.deepEqual(payload.installs.map((item) => item.status).sort(), ["missing", "not-installed", "ok"]);
  assert.deepEqual(await snapshotTree(home), before);

  const corruptHome = path.join(root, "corrupt");
  await makeHome(corruptHome);
  await fs.writeFile(path.join(corruptHome, "installs.json"), "{broken", "utf8");
  const corrupt = await runCli(["list"], { home: corruptHome });
  assertCode(corrupt, 1);
  await cleanup(root);
});

test("list 读 v1 按 v1 语义展示且不迁移", async () => {
  const { root, repo, project, home } = await fixture();
  await makeProject(project);
  await writeRegistry(home, {
    version: 1,
    installs: [{ path: project, repoRoot: repo, registeredAt: "2026-01-01T00:00:00.000Z", lastUpdatedAt: "2026-01-02T00:00:00.000Z", cliVersion: "0.1.0" }],
  });
  const before = await snapshotTree(home);

  const result = await runCli(["list", "--json"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.version, 1);
  assert.equal(payload.installs[0].repoRoot, await normalizePath(repo));
  assert.deepEqual(await snapshotTree(home), before, "list 不迁移、零写入");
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
  assertCode(notFound, 0);
  assert.equal(JSON.parse(notFound.stdout).notFound.length, 1);
  await cleanup(root);
});

test("单项目 update 取消后零写入", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await fs.writeFile(path.join(repo, "skills", "aind-foo", "SKILL.md"), "---\ndescription: changed\n---\n\nnew\n", "utf8");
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
  await fs.writeFile(path.join(repo, "skills", "aind-foo", "SKILL.md"), "---\ndescription: changed\n---\n\nnew\n", "utf8");
  const before = await snapshotTree(project);
  const registryBefore = await readRegistry(home);

  const result = await runCli(["update", "--all"], { home, input: "n\n" });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stdout, /已取消/);
  assert.deepEqual(await snapshotTree(project), before);
  assert.deepEqual(await readRegistry(home), registryBefore);
  await cleanup(root);
});

test("update --all 仅清理项时也请求确认", async () => {
  const { root, repo, home } = await fixture();
  const missing = path.join(root, "missing");
  await writeV2(home, await normalizePath(repo), [entry(await normalizePath(missing))]);

  const result = await runCli(["update", "--all"], { home, input: "n\n" });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stdout, /1 项将清理/);
  assert.match(result.stderr, /清理 1 项失效登记/);
  assert.equal((await readRegistry(home)).installs.length, 1, "取消后不清理");
  await cleanup(root);
});

test("init 对脏源仅警告并继续", async () => {
  const { root, repo, project, home } = await fixture();
  await initGit(repo);
  await fs.writeFile(path.join(repo, "skills", "aind-foo", "dirty.md"), "dirty\n", "utf8");

  const result = await runCli(["init", "--repo", repo, "--target", "opencode", "--yes"], { cwd: project, home });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stderr, /init 仅警告/);
  await fs.access(path.join(project, ".opencode", ".aindops-manifest.json"));
  await cleanup(root);
});

test("目标项目脏仅警告，不阻止 update", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await initGit(project);
  await fs.writeFile(path.join(project, ".opencode", "commands", "aind-foo.md"), "本地改动\n", "utf8");

  const result = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stdout, /目标项目有未提交改动/);
  await cleanup(root);
});

test("list 对无效全局源给出警告", async () => {
  const { root, repo, project, home } = await fixture();
  await initProject(repo, project, home);
  await fs.rm(path.join(repo, "cli"), { recursive: true, force: true });

  const result = await runCli(["list", "--json"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.installs[0].status, "ok");
  assert.ok(payload.sourceWarning);
  assert.equal(payload.source.repoRoot, await normalizePath(repo));
  await cleanup(root);
});

test("update all 不是正式写法；init 拒绝批量参数", async () => {
  const { root, home } = await fixture();
  const updateAll = await runCli(["update", "all"], { home });
  assertCode(updateAll, 1);
  assert.match(updateAll.stderr, /aind update --all/);
  const initAll = await runCli(["init", "--all"], { home });
  assertCode(initAll, 1);
  await cleanup(root);
});

test("固化档参数面：init --push 报 usage 错；update 固化档参数合法", async () => {
  const { root, repo, project, home } = await fixture();
  const initPush = await runCli(["init", "--repo", repo, "--target", "opencode", "--yes", "--push"], {
    cwd: project,
    home,
  });
  assertCode(initPush, 1);
  assert.match(initPush.stderr, /--push 不适用于 aind init/);
  // init 正常装入后再验证 update 面的固化档参数合法
  await initProject(repo, project, home);
  const updatePush = await runCli(["update", "--repo", repo, "--dry-run", "--no-solidify", "--push"], {
    cwd: project,
    home,
  });
  assert.equal(updatePush.code, 0, updatePush.stderr);
  await cleanup(root);
});

test("门禁：init 空源且源为 linked worktree 时报错，不部署不登记", async () => {
  const { root, project, home } = await fixture();
  const worktree = await makeWorktreeSource(root, "repo-worktree");

  const result = await runCli(["init", "--repo", worktree, "--target", "opencode", "--yes"], { cwd: project, home });
  assertCode(result, 1);
  assert.match(result.stderr, /linked worktree/);
  await assert.rejects(fs.access(path.join(project, ".opencode")));
  await assert.rejects(fs.access(path.join(home, "installs.json")));
  await cleanup(root);
});

test("门禁：init --repo worktree --no-register 允许安装", async () => {
  const { root, project, home } = await fixture();
  const worktree = await makeWorktreeSource(root, "repo-worktree");

  const result = await runCli(["init", "--repo", worktree, "--target", "opencode", "--no-register", "--yes"], {
    cwd: project,
    home,
  });
  assert.equal(result.code, 0, result.stderr);
  await fs.access(path.join(project, ".opencode", ".aindops-manifest.json"));
  await assert.rejects(fs.access(path.join(home, "installs.json")));
  await cleanup(root);
});

test("门禁：update --repo worktree 跳过写源但继续更新", async () => {
  const { root, repo, project, home } = await fixture();
  const worktree = await makeWorktreeSource(root, "repo-worktree");
  await initProject(repo, project, home);

  const result = await runCli(["update", "--repo", worktree, "--json", "--yes"], {
    cwd: project,
    home,
  });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stderr, /linked worktree/);
  assert.equal((await readRegistry(home)).source.repoRoot, await normalizePath(repo), "不写源");
  assert.equal(JSON.parse(result.stdout).projects[0].repoRoot, await normalizePath(worktree));
  await cleanup(root);
});

test("unreachable：卷不可达的登记项保留且 --strict 退出 1", { skip: process.platform !== "win32" ? "仅 Windows：需真实卷/盘符 API（Linux 无此语义）" : false }, async (t) => {
  const { root, repo, home } = await fixture();
  const fssync = await import("node:fs");
  let drive = null;
  for (const letter of ["Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"]) {
    if (!fssync.existsSync(`${letter}:/`)) {
      drive = letter;
      break;
    }
  }
  if (!drive) {
    t.skip("没有可用的未挂载盘符");
    return;
  }
  const ghost = `${drive}:/aindops-missing-project`;
  await writeV2(home, await normalizePath(repo), [entry(ghost)]);

  const result = await runCli(["update", "--all", "--json", "--yes"], { home });
  assert.equal(result.code, 0, result.stderr);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.projects[0].status, "unreachable");
  assert.equal(payload.summary.unreachable, 1);
  assert.equal(payload.summary.pruned, 0);
  assert.equal((await readRegistry(home)).installs.length, 1, "不可达项不被清理");

  const strict = await runCli(["update", "--all", "--json", "--yes", "--strict"], { home });
  assertCode(strict, 1);
  await cleanup(root);
});
