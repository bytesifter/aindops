// F-170 诊断面：runNode 在被杀时保留 signal / killed / durationMs，使「超时 ≠ OOM ≠ CLI 真有错」可判
import { test } from "node:test";
import assert from "node:assert/strict";
import {runNode, assertCode } from "./helpers.mjs";

test("runNode 超时被杀：code=null，保留 signal / killed / durationMs 且写进 stderr 诊断行", async () => {
  const result = await runNode(["-e", "setTimeout(() => {}, 5000)"], { timeout: 400 });
  assert.equal(result.code, null, "被杀应保持 code=null（与原语义一致）");
  assert.equal(typeof result.signal, "string");
  assert.ok(result.signal.length > 0, "signal 必须可见（否则无从区分超时与 OOM）");
  assert.equal(result.killed, true);
  assert.ok(result.durationMs >= 300, `durationMs 应接近超时预算，实际 ${result.durationMs}`);
  assert.match(result.stderr, /\[runner-diagnostics\] signal=/);
  assert.match(result.stderr, /durationMs=\d+/);
});

test("runNode 正常非零退出：code 保持数字（[禁止] 被诊断改造吞成 null）", async () => {
  const result = await runNode(["-e", "process.exit(1)"], { timeout: 30000 });
  assert.equal(result.code, 1, "业务错误路径的退出码必须原样保留");
  assert.equal(result.killed, false);
  assert.equal(result.signal, null);
  assert.doesNotMatch(result.stderr, /\[runner-diagnostics\]/, "非被杀态不得写诊断行");
});

test("runNode 正常退出：code=0 且诊断字段为空值", async () => {
  const result = await runNode(["-e", "process.exit(0)"], { timeout: 30000 });
  assertCode(result, 0);
  assert.equal(result.signal, null);
  assert.equal(result.killed, false);
  assert.ok(result.durationMs >= 0);
  assert.doesNotMatch(result.stderr, /\[runner-diagnostics\]/);
});
