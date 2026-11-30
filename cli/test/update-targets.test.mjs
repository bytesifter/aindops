// update 宿主守卫：只更新现存声明面；显式缺失 target 拒绝；prune 收敛 manifest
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

async function writeTargets(project, targets) {
  const manifestPath = path.join(project, ".dsh", ".aindops-manifest.json");
  const doc = JSON.parse(await fs.readFile(manifestPath, "utf8"));
  doc.targets = targets;
  await fs.writeFile(manifestPath, JSON.stringify(doc, null, 2) + "\n", "utf8");
}

test("dsh 项目上 update --target opencode：拒绝，且零写入（不复活死宿主）", async () => {
  const { root, repo, project, home } = await fixture();
  try {
    const init = await runCli(["init", "--repo", repo, "--target", "dsh", "--yes", "--no-register"], {
      cwd: project,
      home,
    });
    assert.equal(init.code, 0, init.stderr);

    const second = await runCli(
      ["update", "--repo", repo, "--target", "opencode", "--yes", "--no-register"],
      { cwd: project, home },
    );
    assert.notEqual(second.code, 0);
    assert.match(second.stderr, /update \[禁止\] 安装新宿主/);
    assert.equal(await exists(path.join(project, ".opencode", "aindops.yaml")), false);

    const read = await readManifest(project);
    assert.deepEqual([...(read.manifest?.targets ?? [])].sort(), ["dsh"]);
  } finally {
    await cleanup(root);
  }
});

test("dsh-only 项目缺省 update：只更 dsh，不新建第二面", async () => {
  const { root, repo, project, home } = await fixture();
  try {
    await runCli(["init", "--repo", repo, "--target", "dsh", "--yes", "--no-register"], {
      cwd: project,
      home,
    });
    await fs.rm(path.join(project, ".dsh", "skills", "aind-foo", "SKILL.md"), { force: true });

    const upd = await runCli(["update", "--repo", repo, "--yes", "--no-register"], { cwd: project, home });
    assert.equal(upd.code, 0, upd.stderr);
    assert.equal(await exists(path.join(project, ".dsh", "skills", "aind-foo", "SKILL.md")), true);
    assert.equal(await exists(path.join(project, ".opencode")), false);
  } finally {
    await cleanup(root);
  }
});

test("manifest 残留已卸宿主：缺省 update 跳过并告警，不重建", async () => {
  const { root, repo, project, home } = await fixture();
  try {
    await runCli(["init", "--repo", repo, "--target", "dsh", "--yes", "--no-register"], {
      cwd: project,
      home,
    });
    await writeTargets(project, ["opencode", "dsh"]);

    const upd = await runCli(["update", "--repo", repo, "--yes", "--no-register"], { cwd: project, home });
    assert.equal(upd.code, 0, upd.stderr);
    assert.match(upd.stderr + upd.stdout, /已卸载宿主 opencode/);
    assert.equal(await exists(path.join(project, ".opencode")), false);

    const read = await readManifest(project);
    assert.deepEqual([...(read.manifest?.targets ?? [])].sort(), ["dsh", "opencode"]);
  } finally {
    await cleanup(root);
  }
});

test("--prune-targets：targets 收敛为现存面，幂等", async () => {
  const { root, repo, project, home } = await fixture();
  try {
    await runCli(["init", "--repo", repo, "--target", "dsh", "--yes", "--no-register"], {
      cwd: project,
      home,
    });
    await writeTargets(project, ["opencode", "dsh"]);

    const first = await runCli(["update", "--repo", repo, "--prune-targets", "--yes", "--no-register"], {
      cwd: project,
      home,
    });
    assert.equal(first.code, 0, first.stderr);
    const read1 = await readManifest(project);
    assert.deepEqual([...(read1.manifest?.targets ?? [])].sort(), ["dsh"]);
    assert.deepEqual(Object.keys(read1.manifest?.faces ?? {}), ["dsh"]);

    const second = await runCli(["update", "--repo", repo, "--prune-targets", "--yes", "--no-register"], {
      cwd: project,
      home,
    });
    assert.equal(second.code, 0, second.stderr);
    assert.match(second.stdout + second.stderr, /无变化|幂等/);
  } finally {
    await cleanup(root);
  }
});

test("--prune-targets 与 --all 连用：usage 错误", async () => {
  const { root, repo, project, home } = await fixture();
  try {
    const res = await runCli(["update", "--all", "--prune-targets", "--repo", repo, "--yes"], {
      cwd: project,
      home,
    });
    assert.notEqual(res.code, 0);
    assert.match(res.stderr, /--prune-targets 只用于单项目/);
  } finally {
    await cleanup(root);
  }
});
