import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as path from "node:path";
import { cleanup, git, gitAvailable, initGit, makeFakeRepo, runCli, tempDir } from "./helpers.mjs";
// 固化机械面（change add-update-solidify-option，design D1-D5/D8）
import {
  branchCurrent,
  solidifyCommit,
  pushCurrent,
  checkTargetDirty,
  headShortSha,
  MAIN_BRANCHES,
} from "../dist/git.js";

const hasGit = await gitAvailable();
const skipGit = hasGit ? false : "环境无 git：固化机械面用例显式跳过并记因（不静默）";

async function tempRepo(dirName) {
  const root = await tempDir();
  const dir = path.join(root, dirName);
  await fs.mkdir(dir, { recursive: true });
  await fs.writeFile(path.join(dir, "README.md"), "fixture\n", "utf8");
  await initGit(dir);
  return { root, dir };
}

test("branchCurrent 主干判定四态：master / main / feature / detached HEAD", { skip: skipGit }, async () => {
  const { root, dir } = await tempRepo("t1");
  try {
    await git(dir, ["branch", "-M", "master"]);
    assert.equal((await branchCurrent(dir)).branch, "master");
    await git(dir, ["branch", "-M", "main"]);
    assert.equal((await branchCurrent(dir)).branch, "main");
    await git(dir, ["checkout", "-b", "feature/x"]);
    assert.equal((await branchCurrent(dir)).branch, "feature/x");
    await git(dir, ["checkout", "--detach"]);
    const detached = await branchCurrent(dir);
    assert.equal(detached.branch, null, "detached HEAD 输出为空，视为非主干");
    assert.equal(detached.unavailable, false);
    assert.equal(MAIN_BRANCHES.includes("master") && MAIN_BRANCHES.includes("main"), true, "主干名闭集（design D3 裁量）");
  } finally {
    await cleanup(root);
  }
});

test("solidifyCommit 范围语义：staged + unstaged + untracked 全入提交，.gitignore 忽略件排除", { skip: skipGit }, async () => {
  const { root, dir } = await tempRepo("t2");
  try {
    await fs.writeFile(path.join(dir, "a.txt"), "base\n", "utf8");
    await git(dir, ["add", "."]);
    await git(dir, ["commit", "-m", "base"]);
    // staged：新文件已 add
    await fs.writeFile(path.join(dir, "staged.txt"), "staged\n", "utf8");
    await git(dir, ["add", "staged.txt"]);
    // unstaged：已跟踪文件的修改
    await fs.writeFile(path.join(dir, "a.txt"), "modified\n", "utf8");
    // untracked：未跟踪新文件
    await fs.writeFile(path.join(dir, "untracked.txt"), "untracked\n", "utf8");
    // .gitignore 忽略件：不入提交（add -A 天然排除）
    await fs.writeFile(path.join(dir, ".gitignore"), "noise.log\n", "utf8");
    await fs.writeFile(path.join(dir, "noise.log"), "noise\n", "utf8");

    const res = await solidifyCommit(dir, "chore(aindops): pre-update abc1234");
    assert.equal(res.ok, true, res.message);
    assert.ok(res.commitSha, "返回新提交短 SHA");
    const names = await git(dir, ["show", "--name-only", "--pretty=format:", "HEAD"]);
    assert.match(names, /staged\.txt/);
    assert.match(names, /a\.txt/);
    assert.match(names, /untracked\.txt/);
    assert.match(names, /\.gitignore/);
    assert.doesNotMatch(names, /noise\.log/, "被忽略件不入提交");
    assert.equal((await git(dir, ["status", "--porcelain"])).trim(), "", "提交后工作区干净（忽略件除外）");
  } finally {
    await cleanup(root);
  }
});

test("solidifyCommit 提交信息模板：pre-update <源短SHA> / update <CLI版本>", { skip: skipGit }, async () => {
  const { root, dir } = await tempRepo("t3");
  try {
    await fs.writeFile(path.join(dir, "x.txt"), "1\n", "utf8");
    const pre = await solidifyCommit(dir, "chore(aindops): pre-update abc1234");
    assert.equal(pre.ok, true, pre.message);
    assert.equal((await git(dir, ["log", "-1", "--pretty=%s"])).trim(), "chore(aindops): pre-update abc1234");
    await fs.writeFile(path.join(dir, "x.txt"), "2\n", "utf8");
    const post = await solidifyCommit(dir, "chore(aindops): update 0.4.0");
    assert.equal(post.ok, true, post.message);
    assert.equal((await git(dir, ["log", "-1", "--pretty=%s"])).trim(), "chore(aindops): update 0.4.0");
  } finally {
    await cleanup(root);
  }
});

test("solidifyCommit 无可提交内容：ok 且不动 HEAD（幂等容错）", { skip: skipGit }, async () => {
  const { root, dir } = await tempRepo("t4");
  try {
    const before = (await git(dir, ["rev-parse", "HEAD"])).trim();
    const res = await solidifyCommit(dir, "chore(aindops): update 0.4.0");
    assert.equal(res.ok, true);
    assert.equal((await git(dir, ["rev-parse", "HEAD"])).trim(), before);
  } finally {
    await cleanup(root);
  }
});

test("solidifyCommit 失败态：pre-commit hook 拒绝时 ok=false 且带原因", { skip: skipGit }, async () => {
  const { root, dir } = await tempRepo("t5");
  try {
    const hooks = path.join(dir, ".git", "hooks");
    await fs.mkdir(hooks, { recursive: true });
    const hook = path.join(hooks, "pre-commit");
    await fs.writeFile(hook, "#!/bin/sh\nexit 1\n", "utf8");
    await fs.chmod(hook, 0o755);
    await fs.writeFile(path.join(dir, "x.txt"), "x\n", "utf8");
    const res = await solidifyCommit(dir, "chore(aindops): pre-update test");
    assert.equal(res.ok, false, "hook 拒绝 → 可警告失败态");
    assert.ok(res.message, "失败带 git 输出原因");
    assert.equal(res.commitSha, null);
  } finally {
    await cleanup(root);
  }
});

test("headShortSha：git 仓返回短 SHA，非 git 目录返回 null", { skip: skipGit }, async () => {
  const { root, dir } = await tempRepo("t6");
  try {
    assert.ok(await headShortSha(dir));
    const plain = path.join(root, "plain");
    await fs.mkdir(plain, { recursive: true });
    assert.equal(await headShortSha(plain), null);
  } finally {
    await cleanup(root);
  }
});

test("pushCurrent 无 upstream：返回可警告失败态（noUpstream）", { skip: skipGit }, async () => {
  const { root, dir } = await tempRepo("t7");
  try {
    const res = await pushCurrent(dir);
    assert.equal(res.ok, false);
    assert.equal(res.noUpstream, true);
    assert.ok(res.message);
  } finally {
    await cleanup(root);
  }
});

test("pushCurrent 推当前分支至 upstream：远端 HEAD 前进至本地 HEAD", { skip: skipGit }, async () => {
  const root = await tempDir();
  const bare = path.join(root, "origin.git");
  const dir = path.join(root, "repo");
  await fs.mkdir(dir, { recursive: true });
  await fs.writeFile(path.join(dir, "README.md"), "fixture\n", "utf8");
  try {
    await git(root, ["init", "--bare", bare]);
    await initGit(dir);
    await git(dir, ["remote", "add", "origin", bare]);
    await git(dir, ["push", "-u", "origin", "HEAD"]);
    const before = (await git(bare, ["rev-parse", "HEAD"])).trim();
    await fs.writeFile(path.join(dir, "n.txt"), "n\n", "utf8");
    const committed = await solidifyCommit(dir, "chore(aindops): update test");
    assert.equal(committed.ok, true, committed.message);
    const res = await pushCurrent(dir);
    assert.equal(res.ok, true, res.message);
    const after = (await git(bare, ["rev-parse", "HEAD"])).trim();
    assert.notEqual(after, before, "远端 SHA 前进");
    assert.equal(after, (await git(dir, ["rev-parse", "HEAD"])).trim(), "远端与本地一致");
  } finally {
    await cleanup(root);
  }
});

test("checkTargetDirty 检查面由调用方传入（design D5：AGENTS.md + 现存宿主装配面）", { skip: skipGit }, async () => {
  const { root, dir } = await tempRepo("t8");
  try {
    await fs.mkdir(path.join(dir, ".dsh", "skills"), { recursive: true });
    await fs.writeFile(path.join(dir, ".dsh", "skills", "x.md"), "x\n", "utf8");
    const dshFace = await checkTargetDirty(dir, [".dsh"]);
    assert.equal(dshFace.dirty, true, "dsh 装配面纳入检查后可检出未提交内容");
    const agentsFace = await checkTargetDirty(dir, ["AGENTS.md"]);
    assert.equal(agentsFace.dirty, false);
    const both = await checkTargetDirty(dir, ["AGENTS.md", ".dsh"]);
    assert.equal(both.dirty, true);
  } finally {
    await cleanup(root);
  }
});

// ---- update 固化端到端（design D1-D4/D8；真 git 仓 + bare 远端 fixture）----

const CLI_VERSION = "0.4.0";

async function makeGitDir(root, name) {
  const dir = path.join(root, name);
  await fs.mkdir(dir, { recursive: true });
  await fs.writeFile(path.join(dir, "README.md"), "fixture\n", "utf8");
  await initGit(dir);
  await git(dir, ["branch", "-M", "master"]);
  return dir;
}

/** 源仓（git 化的 fake repo）+ git 化目标项目 + 临时 AINDOPS_HOME */
async function solidifyFixture() {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  const home = path.join(root, "home");
  await makeFakeRepo(repo);
  await fs.writeFile(path.join(repo, "README.md"), "fixture\n", "utf8");
  await initGit(repo);
  await fs.mkdir(home, { recursive: true });
  await makeGitDir(root, "proj");
  return { root, repo, project, home };
}

async function initProject(repo, project, home, extra = []) {
  const result = await runCli(["init", "--repo", repo, "--target", "opencode", "--yes", ...extra], {
    cwd: project,
    home,
  });
  assert.equal(result.code, 0, result.stderr);
  return result;
}

async function commitAll(dir, message) {
  await git(dir, ["add", "-A"]);
  await git(dir, ["commit", "-m", message]);
}

/** 推进源仓 skills（apply 产生写入），返回新 HEAD 短 SHA */
async function bumpSource(repo) {
  await fs.writeFile(
    path.join(repo, "skills", "aind-foo", "SKILL.md"),
    "---\ndescription: foo skill v2\n---\n\n# foo v2\n",
    "utf8",
  );
  await git(repo, ["add", "-A"]);
  await git(repo, ["commit", "-m", "bump skill v2"]);
  return (await git(repo, ["rev-parse", "--short", "HEAD"])).trim();
}

async function headSubjects(dir, n) {
  const out = await git(dir, ["log", "--pretty=%s", "-n", String(n)]);
  return out.trim().split("\n");
}

async function setUpMasterWithScene(repo, project, home) {
  await initProject(repo, project, home);
  await commitAll(project, "baseline");
  // 现场：unstaged（已跟踪）+ untracked
  await fs.writeFile(path.join(project, ".opencode", "commands", "aind-foo.md"), "本地改动\n", "utf8");
  await fs.writeFile(path.join(project, "notes.md"), "在途笔记\n", "utf8");
}

test("4.1 master 检出双 commit：pre 固化现场、post 固化升级产物，顺序与前缀正确", { skip: skipGit }, async () => {
  const { root, repo, project, home } = await solidifyFixture();
  try {
    await setUpMasterWithScene(repo, project, home);
    const sourceSha = await bumpSource(repo);
    const result = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
    assert.equal(result.code, 0, result.stderr);
    assert.match(result.stdout, /固化：pre /, "stdout 固化汇总行");
    const subjects = await headSubjects(project, 3);
    assert.deepEqual(subjects, [
      `chore(aindops): update ${CLI_VERSION}`,
      `chore(aindops): pre-update ${sourceSha}`,
      "baseline",
    ]);
    const preFiles = await git(project, ["show", "--name-only", "--pretty=format:", "HEAD~1"]);
    assert.match(preFiles, /notes\.md/, "untracked 入 pre 件");
    assert.match(preFiles, /commands[\\/]aind-foo\.md/, "unstaged 改动入 pre 件");
    const postFiles = await git(project, ["show", "--name-only", "--pretty=format:", "HEAD"]);
    assert.match(postFiles, /skills[\\/]aind-foo[\\/]SKILL\.md/, "升级产物入 post 件");
    assert.equal((await git(project, ["status", "--porcelain"])).trim(), "", "升级后工作区干净");
  } finally {
    await cleanup(root);
  }
});

test("4.2 无现场单 commit：干净 master 检出且 apply 有写入 → 只 post 提交", { skip: skipGit }, async () => {
  const { root, repo, project, home } = await solidifyFixture();
  try {
    await initProject(repo, project, home);
    await commitAll(project, "baseline");
    await bumpSource(repo);
    const result = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
    assert.equal(result.code, 0, result.stderr);
    const subjects = await headSubjects(project, 2);
    assert.deepEqual(subjects, [`chore(aindops): update ${CLI_VERSION}`, "baseline"], "只新增一个 post 提交");
    assert.equal((await git(project, ["status", "--porcelain"])).trim(), "");
  } finally {
    await cleanup(root);
  }
});

test("4.3 非 master 检出跳过：零 commit、警告含手工提交指引、apply 结果正常", { skip: skipGit }, async () => {
  const { root, repo, project, home } = await solidifyFixture();
  try {
    await initProject(repo, project, home);
    await commitAll(project, "baseline");
    await git(project, ["checkout", "-b", "feature/x"]);
    await fs.writeFile(path.join(project, ".opencode", "commands", "aind-foo.md"), "本地改动\n", "utf8");
    await fs.writeFile(path.join(project, "notes.md"), "在途笔记\n", "utf8");
    await bumpSource(repo);
    const result = await runCli(["update", "--repo", repo, "--yes"], { cwd: project, home });
    assert.equal(result.code, 0, result.stderr);
    assert.match(result.stdout, /结果：updated/, "apply 结果正常");
    assert.match(result.stdout, /非主干检出跳过固化/);
    assert.match(result.stdout, /手工提交/, "警告含手工提交指引");
    assert.deepEqual(await headSubjects(project, 1), ["baseline"], "零新提交");
    const skill = await fs.readFile(
      path.join(project, ".opencode", "skills", "aind-foo", "SKILL.md"),
      "utf8",
    );
    assert.match(skill, /foo v2/, "apply 照常写入");
    assert.ok((await git(project, ["status", "--porcelain"])).trim().length > 0, "升级产物留在工作区待手工提交");
  } finally {
    await cleanup(root);
  }
});

test("4.4 --no-solidify 档：零 commit 且出现现状警告文案", { skip: skipGit }, async () => {
  const { root, repo, project, home } = await solidifyFixture();
  try {
    await setUpMasterWithScene(repo, project, home);
    await bumpSource(repo);
    const result = await runCli(["update", "--repo", repo, "--yes", "--no-solidify"], { cwd: project, home });
    assert.equal(result.code, 0, result.stderr);
    assert.match(result.stdout, /CLI 不会执行 git commit \/ push/, "回退现状警告文案");
    assert.deepEqual(await headSubjects(project, 1), ["baseline"], "零新提交");
  } finally {
    await cleanup(root);
  }
});

test("4.5 --push 档：主干检出 + bare 远端 upstream，push 后远端前进至 post-commit", { skip: skipGit }, async () => {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  const bare = path.join(root, "origin.git");
  const home = path.join(root, "home");
  try {
    await makeFakeRepo(repo);
    await fs.writeFile(path.join(repo, "README.md"), "fixture\n", "utf8");
    await initGit(repo);
    await fs.mkdir(home, { recursive: true });
    await makeGitDir(root, "proj");
    await git(root, ["init", "--bare", bare]);
    await git(project, ["remote", "add", "origin", bare]);
    await initProject(repo, project, home);
    await commitAll(project, "baseline");
    await git(project, ["push", "-u", "origin", "master"]);
    const before = (await git(bare, ["rev-parse", "HEAD"])).trim();
    await bumpSource(repo);
    const result = await runCli(["update", "--repo", repo, "--yes", "--push"], { cwd: project, home });
    assert.equal(result.code, 0, result.stderr);
    assert.match(result.stdout, /push：已推送/);
    const after = (await git(bare, ["rev-parse", "HEAD"])).trim();
    assert.notEqual(after, before, "远端 SHA 前进");
    assert.equal(after, (await git(project, ["rev-parse", "HEAD"])).trim(), "远端 = 本地 post 后 HEAD");
  } finally {
    await cleanup(root);
  }
});

test("4.5b --push 无 upstream：警告入输出且 update status 不变", { skip: skipGit }, async () => {
  const { root, repo, project, home } = await solidifyFixture();
  try {
    await setUpMasterWithScene(repo, project, home);
    await bumpSource(repo);
    const result = await runCli(["update", "--repo", repo, "--yes", "--push"], { cwd: project, home });
    assert.equal(result.code, 0, result.stderr);
    assert.match(result.stderr, /未推送/, "无 upstream 警告入输出");
    assert.match(result.stdout, /结果：updated/, "push 失败不改 update status");
  } finally {
    await cleanup(root);
  }
});

test("4.5c --push 失败（远端 pre-receive 拒绝）：警告入输出且 update status 不变", { skip: skipGit }, async () => {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  const bare = path.join(root, "origin.git");
  const home = path.join(root, "home");
  try {
    await makeFakeRepo(repo);
    await fs.writeFile(path.join(repo, "README.md"), "fixture\n", "utf8");
    await initGit(repo);
    await fs.mkdir(home, { recursive: true });
    await makeGitDir(root, "proj");
    await git(root, ["init", "--bare", bare]);
    await git(project, ["remote", "add", "origin", bare]);
    await initProject(repo, project, home);
    await commitAll(project, "baseline");
    await git(project, ["push", "-u", "origin", "master"]);
    // 装拒绝 hook：之后所有 push 失败
    const hook = path.join(bare, "hooks", "pre-receive");
    await fs.writeFile(hook, "#!/bin/sh\nexit 1\n", "utf8");
    await fs.chmod(hook, 0o755);
    await bumpSource(repo);
    const result = await runCli(["update", "--repo", repo, "--yes", "--push"], { cwd: project, home });
    assert.equal(result.code, 0, result.stderr);
    assert.match(result.stderr, /push 失败|未推送/, "push 失败警告入输出");
    assert.match(result.stdout, /结果：updated/, "push 失败不改 update status");
    assert.equal(
      (await git(bare, ["rev-parse", "HEAD"])).trim(),
      (await git(project, ["rev-parse", "HEAD~1"])).trim(),
      "远端仍停在上次推送（commit 保留，未推送）",
    );
  } finally {
    await cleanup(root);
  }
});

test("4.6 非 master --push 不推：零 commit 且远端不动、警告复述闸门", { skip: skipGit }, async () => {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  const bare = path.join(root, "origin.git");
  const home = path.join(root, "home");
  try {
    await makeFakeRepo(repo);
    await fs.writeFile(path.join(repo, "README.md"), "fixture\n", "utf8");
    await initGit(repo);
    await fs.mkdir(home, { recursive: true });
    await makeGitDir(root, "proj");
    await git(root, ["init", "--bare", bare]);
    await git(project, ["remote", "add", "origin", bare]);
    await initProject(repo, project, home);
    await commitAll(project, "baseline");
    await git(project, ["checkout", "-b", "feature/x"]);
    await git(project, ["push", "-u", "origin", "feature/x"]);
    await fs.writeFile(path.join(project, ".opencode", "commands", "aind-foo.md"), "本地改动\n", "utf8");
    await bumpSource(repo);
    const result = await runCli(["update", "--repo", repo, "--yes", "--push"], { cwd: project, home });
    assert.equal(result.code, 0, result.stderr);
    assert.deepEqual(await headSubjects(project, 1), ["baseline"], "零新提交");
    assert.equal(
      (await git(bare, ["rev-parse", "refs/heads/feature/x"])).trim(),
      (await git(project, ["rev-parse", "HEAD"])).trim(),
      "远端 SHA 不动",
    );
    assert.match(result.stdout, /--push 在非主干检出不生效/, "警告复述闸门");
    assert.match(result.stdout, /固化：跳过（非主干检出）/, "stdout 固化跳过行");
  } finally {
    await cleanup(root);
  }
});

test("dry-run JSON 固化预告字段：--all 逐项 solidify.mode / preMessage，零写入", { skip: skipGit }, async () => {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const projectA = path.join(root, "proj-a");
  const projectB = path.join(root, "proj-b");
  const home = path.join(root, "home");
  try {
    await makeFakeRepo(repo);
    await fs.writeFile(path.join(repo, "README.md"), "fixture\n", "utf8");
    await initGit(repo);
    await fs.mkdir(home, { recursive: true });
    await makeGitDir(root, "proj-a");
    await makeGitDir(root, "proj-b");
    await initProject(repo, projectA, home);
    await initProject(repo, projectB, home);
    await commitAll(projectA, "baseline");
    await commitAll(projectB, "baseline");
    await git(projectB, ["checkout", "-b", "feature/x"]);
    await fs.writeFile(path.join(projectA, ".opencode", "commands", "aind-foo.md"), "本地改动\n", "utf8");
    const sourceSha = await bumpSource(repo);
    const beforeA = (await git(projectA, ["rev-list", "--count", "HEAD"])).trim();
    const beforeB = (await git(projectB, ["rev-list", "--count", "HEAD"])).trim();

    const result = await runCli(["update", "--all", "--json", "--dry-run"], { cwd: root, home });
    assert.equal(result.code, 0, result.stderr);
    const payload = JSON.parse(result.stdout);
    assert.equal(payload.projects.length, 2);
    const byPath = new Map(payload.projects.map((p) => [path.basename(p.path), p]));
    const a = byPath.get("proj-a");
    const b = byPath.get("proj-b");
    assert.equal(a.solidify.mode, "on", "master 项预告 mode=on");
    assert.equal(a.solidify.preMessage, `chore(aindops): pre-update ${sourceSha}`, "预告含源短 SHA 的 pre 消息");
    assert.equal(a.solidify.postMessage, `chore(aindops): update ${CLI_VERSION}`);
    assert.equal(a.solidify.preCommitSha, null, "dry-run 不含执行 SHA");
    assert.equal(b.solidify.mode, "non-main", "非 master 项预告 mode=non-main");
    assert.equal((await git(projectA, ["rev-list", "--count", "HEAD"])).trim(), beforeA, "零写入");
    assert.equal((await git(projectB, ["rev-list", "--count", "HEAD"])).trim(), beforeB, "零写入");
  } finally {
    await cleanup(root);
  }
});

test("4.7 --all 批量固化：master 项固化、非 master 项入跳过报告，stdout 与 --json 一致", { skip: skipGit }, async () => {
  // 场景 A（stdout）：A=master 固化，B=feature 跳过
  {
    const root = await tempDir();
    const repo = path.join(root, "repo");
    const projectA = path.join(root, "proj-a");
    const projectB = path.join(root, "proj-b");
    const home = path.join(root, "home");
    try {
      await makeFakeRepo(repo);
      await fs.writeFile(path.join(repo, "README.md"), "fixture\n", "utf8");
      await initGit(repo);
      await fs.mkdir(home, { recursive: true });
      await makeGitDir(root, "proj-a");
      await makeGitDir(root, "proj-b");
      await initProject(repo, projectA, home);
      await initProject(repo, projectB, home);
      await commitAll(projectA, "baseline");
      await commitAll(projectB, "baseline");
      await git(projectB, ["checkout", "-b", "feature/x"]);
      // 现场放宿主面内（检查面可见 → 预检预告 + pre 提交）
      await fs.writeFile(path.join(projectA, ".opencode", "commands", "aind-foo.md"), "本地改动\n", "utf8");
      await bumpSource(repo);
      const result = await runCli(["update", "--all", "--yes"], { cwd: root, home });
      assert.equal(result.code, 0, result.stderr);
      assert.match(result.stdout, /固化：pre /, "master 项 stdout 固化行");
      assert.match(result.stdout, /固化：跳过（非主干检出）/, "非 master 项 stdout 跳过行");
      assert.match(result.stderr, /非主干检出跳过固化/, "非 master 项警告");
    } finally {
      await cleanup(root);
    }
  }
  // 场景 B（--json）：projects[].solidify 字段与 stdout 对应
  {
    const root = await tempDir();
    const repo = path.join(root, "repo");
    const projectA = path.join(root, "proj-a");
    const projectB = path.join(root, "proj-b");
    const home = path.join(root, "home");
    try {
      await makeFakeRepo(repo);
      await fs.writeFile(path.join(repo, "README.md"), "fixture\n", "utf8");
      await initGit(repo);
      await fs.mkdir(home, { recursive: true });
      await makeGitDir(root, "proj-a");
      await makeGitDir(root, "proj-b");
      await initProject(repo, projectA, home);
      await initProject(repo, projectB, home);
      await commitAll(projectA, "baseline");
      await commitAll(projectB, "baseline");
      await git(projectB, ["checkout", "-b", "feature/x"]);
      await fs.writeFile(path.join(projectA, ".opencode", "commands", "aind-foo.md"), "本地改动\n", "utf8");
      await bumpSource(repo);
      const result = await runCli(["update", "--all", "--json", "--yes"], { cwd: root, home });
      assert.equal(result.code, 0, result.stderr);
      const payload = JSON.parse(result.stdout);
      assert.equal(payload.projects.length, 2);
      const byPath = new Map(payload.projects.map((p) => [path.basename(p.path), p]));
      const a = byPath.get("proj-a");
      const b = byPath.get("proj-b");
      assert.equal(a.solidify.mode, "on");
      assert.ok(a.solidify.preCommitSha, "master 项 pre 短 SHA 入 JSON");
      assert.equal(a.solidify.postMessage, `chore(aindops): update ${CLI_VERSION}`);
      assert.equal(b.solidify.mode, "non-main", "非 master 项 mode=non-main 入 JSON");
      assert.equal(b.solidify.preCommitSha, null);
      assert.equal(b.solidify.postCommitSha, null);
    } finally {
      await cleanup(root);
    }
  }
});
