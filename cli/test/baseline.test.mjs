import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const pkgUrl = new URL("../package.json", import.meta.url);
const readmeUrl = new URL("../README.md", import.meta.url);

function readJson(url) {
  return JSON.parse(readFileSync(url, "utf8"));
}

function majorOf(range) {
  const m = String(range).match(/\d+/);
  return m ? Number(m[0]) : NaN;
}

test("engines 只声明仍在维护的 Node 下限（>=22）", () => {
  const pkg = readJson(pkgUrl);
  assert.equal(pkg.engines?.node, ">=22");
});

test("开发依赖位于现行 major（typescript 7 / @types/node 24）", () => {
  const pkg = readJson(pkgUrl);
  assert.ok(majorOf(pkg.devDependencies?.typescript) >= 7, pkg.devDependencies?.typescript);
  assert.ok(majorOf(pkg.devDependencies?.["@types/node"]) >= 24, pkg.devDependencies?.["@types/node"]);
});

test("README 明示 Node.js >= 22 运行时要求", () => {
  const readme = readFileSync(readmeUrl, "utf8");
  assert.ok(readme.includes("Node.js ≥ 22"), "README 缺「Node.js ≥ 22」要求行");
});
