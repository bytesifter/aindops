// 宿主 profile 数据表单测：两行字段、命令面有无、未知 target 报错、manifest 落点
import { test } from "node:test";
import assert from "node:assert/strict";
import * as path from "node:path";

import {
  HOST_PROFILES,
  SUPPORTED_TARGETS,
  hasCommandsFace,
  hostProfile,
  isSupportedTarget,
} from "../dist/hosts.js";
import { projectManifestPath } from "../dist/opencode.js";

test("SUPPORTED_TARGETS 为 opencode 与 dsh", () => {
  assert.deepEqual([...SUPPORTED_TARGETS], ["opencode", "dsh"]);
});

test("opencode profile 字段", () => {
  const p = HOST_PROFILES.opencode;
  assert.equal(p.id, "opencode");
  assert.equal(p.hostDir, ".opencode");
  assert.equal(p.skillsSubdir, "skills");
  assert.equal(p.commandsSubdir, "commands");
  assert.equal(p.machinesSubdir, "machines");
  assert.equal(p.manifestFile, ".aindops-manifest.json");
  assert.equal(hasCommandsFace(p), true);
});

test("dsh profile 字段：无命令面", () => {
  const p = HOST_PROFILES.dsh;
  assert.equal(p.id, "dsh");
  assert.equal(p.hostDir, ".dsh");
  assert.equal(p.skillsSubdir, "skills");
  assert.equal(p.commandsSubdir, null);
  assert.equal(p.machinesSubdir, "machines");
  assert.equal(hasCommandsFace(p), false);
});

test("hostProfile 取已知宿主、未知宿主抛错", () => {
  assert.equal(hostProfile("dsh").hostDir, ".dsh");
  assert.throws(() => hostProfile("claude-code"), /暂不支持/);
  assert.equal(isSupportedTarget("dsh"), true);
  assert.equal(isSupportedTarget("claude-code"), false);
});

test("manifest 路径按宿主落点", () => {
  assert.equal(projectManifestPath("proj"), path.join("proj", ".opencode", ".aindops-manifest.json"));
  assert.equal(projectManifestPath("proj", "dsh"), path.join("proj", ".dsh", ".aindops-manifest.json"));
});
