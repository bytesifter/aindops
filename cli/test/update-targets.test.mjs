// 多宿主 update 语义：缺省更新全部已装宿主、--target 显式限定
import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as path from "node:path";

import { cleanup, makeFakeRepo, makeHome, makeProject, runCli, tempDir } from "./helpers.mjs";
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

async function exists(targetPath) {
  try {
    await fs.access(targetPath);
    return true;
  } catch {
    return false;
  }
}

test("dsh 装配后叠加 opencode：manifest 记两个 target", async () => {
  const { root, repo, project, home } = await fixture();
  try {
    const first = await runCli(["init", "--repo", repo, "--target", "dsh", "--yes", "--no-register"], {
      cwd: project,
      home,
    });
    assert.equal(first.code, 0, first.stderr);

    const second = await runCli(
      ["update", "--repo", repo, "--target", "opencode", "--yes", "--no-register"],
      { cwd: project, home },
    );
    assert.equal(second.code, 0, second.stderr);

    assert.equal(await exists(path.join(project, ".opencode", "skills", "and-foo", "SKILL.md")), true);
    assert.equal(await exists(path.join(project, ".dsh", "skills", "and-foo", "SKILL.md")), true);

    const read = await readManifest(project);
    assert.deepEqual([...(read.manifest?.targets ?? [])].sort(), ["dsh", "opencode"]);
    assert.deepEqual(Object.keys(read.manifest?.faces ?? {}).sort(), ["dsh", "opencode"]);
  } finally {
    await cleanup(root);
  }
});

test("缺省 update 覆盖全部已装宿主；--target 只更一个", async () => {
  const { root, repo, project, home } = await fixture();
  try {
    await runCli(["init", "--repo", repo, "--target", "dsh", "--yes", "--no-register"], {
      cwd: project,
      home,
    });
    await runCli(["update", "--repo", repo, "--target", "opencode", "--yes", "--no-register"], {
      cwd: project,
      home,
    });

    const dshSkill = path.join(project, ".dsh", "skills", "and-foo", "SKILL.md");
    const openSkill = path.join(project, ".opencode", "skills", "and-foo", "SKILL.md");
    await fs.rm(dshSkill, { force: true });
    await fs.rm(openSkill, { force: true });

    // 显式 --target dsh：只应恢复 dsh 侧
    const one = await runCli(
      ["update", "--repo", repo, "--target", "dsh", "--yes", "--no-register"],
      { cwd: project, home },
    );
    assert.equal(one.code, 0, one.stderr);
    assert.equal(await exists(dshSkill), true);
    assert.equal(await exists(openSkill), false);

    // 缺省：应恢复 opencode 侧（manifest 中两个 target 全遍历）
    const all = await runCli(["update", "--repo", repo, "--yes", "--no-register"], {
      cwd: project,
      home,
    });
    assert.equal(all.code, 0, all.stderr);
    assert.equal(await exists(openSkill), true);

    const read = await readManifest(project);
    assert.deepEqual([...(read.manifest?.targets ?? [])].sort(), ["dsh", "opencode"]);
  } finally {
    await cleanup(root);
  }
});
