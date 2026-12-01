import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import path from "node:path";
import test from "node:test";

import {
  cleanup,
  makeFakeRepo,
  makeHome,
  makeProject,
  runCli,
  snapshotTree,
  tempDir,
} from "./helpers.mjs";

async function fixture() {
  const root = await tempDir("aindops-upgrade-");
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  const home = path.join(root, "home");
  await makeFakeRepo(repo);
  await makeProject(project);
  await makeHome(home);
  await fs.mkdir(path.join(project, ".dsh", "skills", "and-foo"), { recursive: true });
  await fs.writeFile(path.join(project, ".dsh", "andops.yaml"), "env: auto\n", "utf8");
  await fs.writeFile(
    path.join(project, ".dsh", ".andops-manifest.json"),
    JSON.stringify({ cliVersion: "0.3.0", schema: 1, targets: ["dsh"], faces: { dsh: { skills: ["and-foo"] } } }),
    "utf8",
  );
  await fs.writeFile(
    path.join(project, ".dsh", "skills", "and-foo", "SKILL.md"),
    "---\nname: and-foo\ndescription: foo\n---\n",
    "utf8",
  );
  return { root, repo, project, home };
}

test("upgrade --dry-run 零写入", async () => {
  const { root, repo, project, home } = await fixture();
  const before = await snapshotTree(root);
  const result = await runCli(["upgrade", "--project", project, "--repo", repo, "--dry-run"], { home });
  assert.equal(result.code, 0, result.stderr);
  assert.match(result.stdout, /DRY-RUN/);
  assert.deepEqual(await snapshotTree(root), before);
  await cleanup(root);
});

test("upgrade --project 迁移声明 / 清单 / 技能，删除旧面", async () => {
  const { root, repo, project, home } = await fixture();
  const result = await runCli(["upgrade", "--project", project, "--repo", repo, "--yes"], { home });
  assert.equal(result.code, 0, result.stderr);
  await fs.access(path.join(project, ".dsh", "aindops.yaml"));
  await fs.access(path.join(project, ".dsh", ".aindops-manifest.json"));
  await fs.access(path.join(project, ".dsh", "skills", "aind-foo", "SKILL.md"));
  await assert.rejects(fs.access(path.join(project, ".dsh", "andops.yaml")));
  await assert.rejects(fs.access(path.join(project, ".dsh", ".andops-manifest.json")));
  await assert.rejects(fs.access(path.join(project, ".dsh", "skills", "and-foo")));
  const manifest = JSON.parse(await fs.readFile(path.join(project, ".dsh", ".aindops-manifest.json"), "utf8"));
  assert.deepEqual(manifest.faces.dsh.skills, ["aind-foo", "_shared"]);
  await cleanup(root);
});

test("upgrade 幂等：第二次 already-migrated", async () => {
  const { root, repo, project, home } = await fixture();
  const first = await runCli(["upgrade", "--project", project, "--repo", repo, "--yes"], { home });
  assert.equal(first.code, 0, first.stderr);
  const second = await runCli(["upgrade", "--project", project, "--repo", repo, "--yes"], { home });
  assert.equal(second.code, 0, second.stderr);
  assert.match(second.stdout, /ALREADY-MIGRATED/);
  await cleanup(root);
});
