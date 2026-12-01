import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as os from "node:os";
import * as path from "node:path";
import { inspectPath } from "../dist/paths.js";

test("存在路径判定为 present", async () => {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), "aindops-path-"));
  assert.equal(await inspectPath(dir), "present");
  await fs.rm(dir, { recursive: true, force: true });
});

test("卷可达但目录不存在判定为 missing", async () => {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), "aindops-path-"));
  const missing = path.join(dir, "does-not-exist");
  assert.equal(await inspectPath(missing), "missing");
  await fs.rm(dir, { recursive: true, force: true });
});

test("卷根不存在判定为 unreachable", { skip: process.platform !== "win32" ? "仅 Windows：需真实卷/盘符 API（Linux 无此语义）" : false }, async (t) => {
  const fssync = await import("node:fs");
  let root = null;
  for (const letter of ["Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"]) {
    const candidate = `${letter}:/`;
    if (!fssync.existsSync(candidate)) {
      root = candidate;
      break;
    }
  }
  if (!root) {
    t.skip("没有可用的未挂载盘符");
    return;
  }
  assert.equal(await inspectPath(`${root}aindops-missing`), "unreachable");
});
