// dsh 装配面单测：技能落 .dsh/skills、无命令面、manifest 带 targets；默认 opencode 不回归
import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as path from "node:path";

import { cleanup, makeFakeRepo, makeHome, makeProject, runCli, tempDir } from "./helpers.mjs";
import { manifestFaces, readManifest } from "../dist/opencode.js";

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

async function exists(targetPath) {
  try {
    await fs.access(targetPath);
    return true;
  } catch {
    return false;
  }
}

test("init --target dsh：技能落 .dsh/skills、无 commands 面、manifest 带 targets", async () => {
  const { root, repo, project, home } = await fixture();
  try {
    const result = await runCli(
      ["init", "--repo", repo, "--target", "dsh", "--yes", "--no-register"],
      { cwd: project, home },
    );
    assert.equal(result.code, 0, result.stderr);

    assert.equal(await exists(path.join(project, ".dsh", "skills", "and-foo", "SKILL.md")), true);
    assert.equal(await exists(path.join(project, ".dsh", "skills", "_shared", "util.md")), true);
    assert.equal(await exists(path.join(project, ".dsh", "commands")), false);
    assert.equal(await exists(path.join(project, ".dsh", "andops.yaml")), true);
    assert.equal(await exists(path.join(project, ".dsh", "machines", ".gitkeep")), true);
    assert.equal(await exists(path.join(project, ".opencode")), false);

    const read = await readManifest(project, "dsh");
    assert.equal(read.warning, undefined);
    assert.deepEqual(read.manifest?.targets, ["dsh"]);
    const faces = manifestFaces(read.manifest);
    assert.deepEqual(faces.dsh.commands, []);
    assert.deepEqual(faces.dsh.skills, ["and-foo", "_shared"]);
  } finally {
    await cleanup(root);
  }
});

test("init 默认 target 仍为 opencode：commands 与 .opencode/skills 齐备", async () => {
  const { root, repo, project, home } = await fixture();
  try {
    const result = await runCli(["init", "--repo", repo, "--yes", "--no-register"], {
      cwd: project,
      home,
    });
    assert.equal(result.code, 0, result.stderr);

    assert.equal(await exists(path.join(project, ".opencode", "commands", "and-foo.md")), true);
    assert.equal(await exists(path.join(project, ".opencode", "skills", "and-foo", "SKILL.md")), true);
    assert.equal(await exists(path.join(project, ".dsh")), false);

    const read = await readManifest(project);
    assert.deepEqual(read.manifest?.targets, ["opencode"]);
  } finally {
    await cleanup(root);
  }
});
