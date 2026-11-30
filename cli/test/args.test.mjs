import { test } from "node:test";
import assert from "node:assert/strict";
import { parseArgs, usage, UsageError } from "../dist/args.js";

function parses(argv) {
  return parseArgs(argv);
}

test("update all 报错并提示 --all", () => {
  assert.throws(() => parses(["update", "all"]), (err) => {
    assert.ok(err instanceof UsageError);
    assert.match(err.message, /aind update --all/);
    return true;
  });
});

test("init 拒绝批量 / dry-run / json / force-agents 参数", () => {
  for (const flag of ["--all", "--dry-run", "--json", "--force-agents", "--strict", "--include-worktrees", "--allow-dirty-source"]) {
    assert.throws(() => parses(["init", flag]), UsageError, flag);
  }
});

test("--include-worktrees 无 --all 报错", () => {
  assert.throws(() => parses(["update", "--include-worktrees"]), /只能与 --all/);
});

test("--skip-worktrees 已退役并提示替代参数", () => {
  for (const argv of [
    ["update", "--skip-worktrees"],
    ["update", "--all", "--skip-worktrees"],
    ["update", "--all", "--skip-worktrees=true"],
  ]) {
    assert.throws(() => parses(argv), (err) => {
      assert.ok(err instanceof UsageError);
      assert.match(err.message, /已退役/);
      assert.match(err.message, /--include-worktrees/);
      return true;
    });
  }
});

test("list / forget 拒绝 --no-register", () => {
  assert.throws(() => parses(["list", "--no-register"]), UsageError);
  assert.throws(() => parses(["forget", "x", "--no-register"]), UsageError);
});

test("未知参数与未知命令报错", () => {
  assert.throws(() => parses(["update", "--nope"]), /未知参数/);
  assert.throws(() => parses(["bogus"]), /未知命令/);
});

test("合法组合可用", () => {
  const args = parses([
    "update",
    "--all",
    "--yes",
    "--json",
    "--dry-run",
    "--include-worktrees",
    "--strict",
    "--force-agents",
    "--allow-dirty-source",
    "--no-register",
    "--repo=D:/repo",
    "--target",
    "opencode",
  ]);
  assert.equal(args.command, "update");
  assert.equal(args.all, true);
  assert.equal(args.yes, true);
  assert.equal(args.json, true);
  assert.equal(args.dryRun, true);
  assert.equal(args.includeWorktrees, true);
  assert.equal(args.strict, true);
  assert.equal(args.forceAgents, true);
  assert.equal(args.allowDirtySource, true);
  assert.equal(args.noRegister, true);
  assert.equal(args.repo, "D:/repo");
  assert.equal(args.target, "opencode");
});

test("-- 之后的 token 作为位置参数", () => {
  const args = parses(["forget", "--", "--weird-path", "-x"]);
  assert.deepEqual(args.paths, ["--weird-path", "-x"]);
});

test("forget 需要至少一个路径", () => {
  assert.throws(() => parses(["forget"]), /至少一个路径/);
});

test("值参数缺值报错", () => {
  assert.throws(() => parses(["update", "--repo"]), /缺少值/);
  assert.throws(() => parses(["update", "--repo", "--yes"]), /缺少值/);
  assert.throws(() => parses(["update", "--repo="]), /缺少值/);
});

test("布尔参数不接受 = 值", () => {
  assert.throws(() => parses(["update", "--yes=true"]), /不接受 = 值/);
});

test("多余 positional 报错", () => {
  assert.throws(() => parses(["init", "extra"]), /不接受位置参数/);
  assert.throws(() => parses(["update", "extra"]), /不接受位置参数/);
  assert.throws(() => parses(["list", "extra"]), /不接受位置参数/);
});

test("help / version / 无命令", () => {
  assert.equal(parses(["--help"]).command, "help");
  assert.equal(parses(["update", "--help"]).command, "help");
  assert.equal(parses(["--version"]).command, "version");
  assert.throws(() => parses([]), /缺少命令/);
});

test("-y 等价 --yes", () => {
  assert.equal(parses(["update", "-y"]).yes, true);
});

test("usage 文案：--include-worktrees 与 linked worktree 语义", () => {
  const text = usage();
  assert.match(text, /--include-worktrees/);
  assert.doesNotMatch(text, /--skip-worktrees/);
  assert.match(text, /linked worktree/);
  assert.match(text, /主工作树/);
});
