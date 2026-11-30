// manifest 单目标/双目标结构 + 声明面根落点单测
import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as os from "node:os";
import * as path from "node:path";

import { manifestFaces, manifestTargetsOf, projectManifestPath } from "../dist/opencode.js";

test("旧版扁平 faces 按 opencode 单宿主迁移", () => {
  const legacy = { faces: { agentsMd: true, commands: ["aind-foo"], skills: ["aind-foo", "_shared"] } };
  assert.deepEqual(manifestTargetsOf(legacy), ["opencode"]);
  assert.equal(manifestFaces(legacy).opencode.commands[0], "aind-foo");
});

test("双目标 manifest：targets 与逐宿主 faces", () => {
  const manifest = {
    targets: ["opencode", "dsh"],
    faces: {
      opencode: { agentsMd: true, commands: ["aind-foo"], skills: ["aind-foo"] },
      dsh: { agentsMd: true, commands: [], skills: ["aind-foo"] },
    },
  };
  assert.deepEqual(manifestTargetsOf(manifest), ["opencode", "dsh"]);
  assert.deepEqual(manifestFaces(manifest).dsh.commands, []);
  assert.deepEqual(Object.keys(manifestFaces(manifest)).sort(), ["dsh", "opencode"]);
});

test("manifest 落在声明面根（.opencode 或 .dsh）", async () => {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), "aindops-manifest-"));
  try {
    const openProject = path.join(root, "a");
    await fs.mkdir(path.join(openProject, ".opencode"), { recursive: true });
    await fs.writeFile(path.join(openProject, ".opencode", "aindops.yaml"), "env: auto\n");
    assert.equal(
      projectManifestPath(openProject, "dsh"),
      path.join(openProject, ".opencode", ".aindops-manifest.json"),
    );

    const dshProject = path.join(root, "b");
    await fs.mkdir(path.join(dshProject, ".dsh"), { recursive: true });
    await fs.writeFile(path.join(dshProject, ".dsh", "aindops.yaml"), "env: auto\n");
    assert.equal(
      projectManifestPath(dshProject),
      path.join(dshProject, ".dsh", ".aindops-manifest.json"),
    );
  } finally {
    await fs.rm(root, { recursive: true, force: true });
  }
});
