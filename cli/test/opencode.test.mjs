import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as path from "node:path";
import { tempDir, cleanup, makeFakeRepo, snapshotTree } from "./helpers.mjs";
import { detectLinkedWorktree, isInstalledProject } from "../dist/project.js";
import {
  applyNormMigration,
  applyUpdate,
  buildUpdatePlan,
  deployInit,
  deployProjectNormDir,
  planNormMigration,
  planStatus,
  projectManifestPath,
  readManifest,
} from "../dist/opencode.js";
import { sha256, POINTER_MARKER } from "../dist/agents.js";

async function setupInstalled() {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  await makeFakeRepo(repo);
  await fs.mkdir(project, { recursive: true });
  await deployInit({ repoRoot: repo, targetDir: project, yes: true });
  return { root, repo, project };
}

test("已安装判定：manifest / 旧 command / 旧 skill；其余不算", async () => {
  const root = await tempDir();
  async function project(name) {
    const dir = path.join(root, name);
    await fs.mkdir(path.join(dir, ".opencode"), { recursive: true });
    return dir;
  }

  const manifest = await project("manifest");
  await fs.writeFile(path.join(manifest, ".opencode", ".aindops-manifest.json"), "{}", "utf8");
  assert.equal(await isInstalledProject(manifest), true);

  const command = await project("command");
  await fs.mkdir(path.join(command, ".opencode", "commands"), { recursive: true });
  await fs.writeFile(path.join(command, ".opencode", "commands", "aind-x.md"), "x", "utf8");
  assert.equal(await isInstalledProject(command), true);

  const skill = await project("skill");
  await fs.mkdir(path.join(skill, ".opencode", "skills", "aind-x"), { recursive: true });
  assert.equal(await isInstalledProject(skill), true);

  const empty = await project("empty");
  assert.equal(await isInstalledProject(empty), false);

  const agents = await project("agents");
  await fs.writeFile(path.join(agents, "AGENTS.md"), "x", "utf8");
  assert.equal(await isInstalledProject(agents), false);

  const shared = await project("shared");
  await fs.mkdir(path.join(shared, ".opencode", "skills", "_shared"), { recursive: true });
  assert.equal(await isInstalledProject(shared), false);

  await cleanup(root);
});

test("linked worktree 检测：commondir / 普通 repo / submodule-like / 解析失败", async () => {
  const root = await tempDir();

  const wt = path.join(root, "wt");
  await fs.mkdir(wt, { recursive: true });
  const gitdir = path.join(root, "git", "worktrees", "wt");
  await fs.mkdir(gitdir, { recursive: true });
  await fs.writeFile(path.join(gitdir, "commondir"), "../..", "utf8");
  await fs.writeFile(path.join(wt, ".git"), `gitdir: ${path.relative(wt, gitdir).replace(/\\/g, "/")}\n`, "utf8");
  assert.deepEqual(await detectLinkedWorktree(wt), { linked: true });

  const normal = path.join(root, "normal");
  await fs.mkdir(path.join(normal, ".git"), { recursive: true });
  assert.equal((await detectLinkedWorktree(normal)).linked, false);

  const submodule = path.join(root, "submodule");
  await fs.mkdir(submodule, { recursive: true });
  await fs.mkdir(path.join(root, "git", "modules", "sub"), { recursive: true });
  await fs.writeFile(path.join(submodule, ".git"), "gitdir: ../git/modules/sub\n", "utf8");
  assert.equal((await detectLinkedWorktree(submodule)).linked, false);

  const broken = path.join(root, "broken");
  await fs.mkdir(broken, { recursive: true });
  await fs.writeFile(path.join(broken, ".git"), "not a gitdir line\n", "utf8");
  const result = await detectLinkedWorktree(broken);
  assert.equal(result.linked, false);
  assert.ok(result.warning);
  await cleanup(root);
});

test("init 写入标记 / 哈希 / manifest；已有 AGENTS 严格中断", async () => {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  await makeFakeRepo(repo);
  await fs.mkdir(project, { recursive: true });

  await deployInit({ repoRoot: repo, targetDir: project, yes: true });
  const agents = await fs.readFile(path.join(project, "AGENTS.md"), "utf8");
  assert.equal(agents.split("\n")[0], POINTER_MARKER);
  const manifest = (await readManifest(project)).manifest;
  assert.equal(manifest.agentsMdSha256, sha256(agents));

  const blockedProject = path.join(root, "blocked");
  await fs.mkdir(blockedProject, { recursive: true });
  await fs.writeFile(path.join(blockedProject, "AGENTS.md"), "# existing\n", "utf8");
  await assert.rejects(
    deployInit({ repoRoot: repo, targetDir: blockedProject, yes: true }),
    /已存在 AGENTS\.md/,
  );
  await assert.rejects(fs.access(path.join(blockedProject, ".opencode")));
  await cleanup(root);
});

test("plan 只读：前后目录树与 manifest 不变", async () => {
  const { root, repo, project } = await setupInstalled();
  const before = await snapshotTree(project);
  await buildUpdatePlan({ repoRoot: repo, targetDir: project });
  const after = await snapshotTree(project);
  assert.deepEqual(after, before);
  await cleanup(root);
});

test("apply 刷新 AGENTS / 新哈希；第二次 update 不变", async () => {
  const { root, repo, project } = await setupInstalled();
  const template = await fs.readFile(path.join(repo, "cli", "templates", "AGENTS.md.template"), "utf8");
  await fs.writeFile(
    path.join(repo, "cli", "templates", "AGENTS.md.template"),
    `${template}\n新增一行团队约定。\n`,
    "utf8",
  );

  const plan = await buildUpdatePlan({ repoRoot: repo, targetDir: project });
  assert.equal(plan.agents.action, "refresh");
  assert.equal(planStatus(plan), "updated");
  const result = await applyUpdate(plan);
  assert.equal(result.status, "updated");

  const agents = await fs.readFile(path.join(project, "AGENTS.md"), "utf8");
  assert.ok(agents.includes("新增一行团队约定。"));
  const manifest = (await readManifest(project)).manifest;
  assert.equal(manifest.agentsMdSha256, sha256(agents));

  const secondPlan = await buildUpdatePlan({ repoRoot: repo, targetDir: project });
  assert.equal(secondPlan.agents.action, "noop");
  assert.equal(planStatus(secondPlan), "unchanged");
  const second = await applyUpdate(secondPlan);
  assert.equal(second.status, "unchanged");
  await cleanup(root);
});

test("blocked AGENTS 保留旧哈希；--force-agents 放行", async () => {
  const { root, repo, project } = await setupInstalled();
  const agentsPath = path.join(project, "AGENTS.md");
  const oldHash = (await readManifest(project)).manifest.agentsMdSha256;
  await fs.writeFile(agentsPath, `${POINTER_MARKER}\n# 自定义\n\n用户自己的规范\n`, "utf8");

  const plan = await buildUpdatePlan({ repoRoot: repo, targetDir: project });
  assert.equal(plan.agents.action, "blocked");
  assert.equal(planStatus(plan), "blocked");
  const result = await applyUpdate(plan);
  assert.equal(result.status, "blocked");
  assert.equal((await fs.readFile(agentsPath, "utf8")).includes("用户自己的规范"), true);
  assert.equal((await readManifest(project)).manifest.agentsMdSha256, oldHash);

  const forced = await buildUpdatePlan({ repoRoot: repo, targetDir: project, forceAgents: true });
  assert.equal(forced.agents.action, "refresh");
  const forcedResult = await applyUpdate(forced, { forceAgents: true });
  assert.equal(forcedResult.status, "updated");
  const forcedAgents = await fs.readFile(agentsPath, "utf8");
  assert.equal(forcedAgents.includes(POINTER_MARKER), true);
  assert.equal(forcedAgents.includes("用户自己的规范"), false);
  assert.equal((await readManifest(project)).manifest.agentsMdSha256, sha256(forcedAgents));
  await cleanup(root);
});

test("AGENTS blocked 但其他面可写 → partial，并保留 AGENTS", async () => {
  const { root, repo, project } = await setupInstalled();
  const oldHash = (await readManifest(project)).manifest.agentsMdSha256;
  await fs.writeFile(
    path.join(project, "AGENTS.md"),
    `${POINTER_MARKER}\n# 自定义\n\n用户自己的规范\n`,
    "utf8",
  );
  await fs.writeFile(path.join(repo, "skills", "aind-foo", "SKILL.md"), "---\ndescription: changed\n---\n\nnew\n", "utf8");

  const plan = await buildUpdatePlan({ repoRoot: repo, targetDir: project });
  assert.equal(plan.agents.action, "blocked");
  assert.equal(planStatus(plan), "partial");
  const result = await applyUpdate(plan);
  assert.equal(result.status, "partial");
  assert.ok((await fs.readFile(path.join(project, ".opencode", "skills", "aind-foo", "SKILL.md"), "utf8")).includes("new"));
  assert.equal((await readManifest(project)).manifest.agentsMdSha256, oldHash);
  await cleanup(root);
});

test("plan 后用户改 AGENTS：apply 降级 blocked", async () => {
  const { root, repo, project } = await setupInstalled();
  const template = await fs.readFile(path.join(repo, "cli", "templates", "AGENTS.md.template"), "utf8");
  await fs.writeFile(path.join(repo, "cli", "templates", "AGENTS.md.template"), `${template}\nnew\n`, "utf8");
  const plan = await buildUpdatePlan({ repoRoot: repo, targetDir: project });
  assert.equal(plan.agents.action, "refresh");

  await fs.writeFile(path.join(project, "AGENTS.md"), "# 用户刚改过\n", "utf8");
  const result = await applyUpdate(plan);
  assert.equal(result.status, "blocked");
  assert.equal(await fs.readFile(path.join(project, "AGENTS.md"), "utf8"), "# 用户刚改过\n");
  await cleanup(root);
});

test("prune 清理退役 command / skill / _shared 文件，不碰命名空间外", async () => {
  const { root, repo, project } = await setupInstalled();
  const open = path.join(project, ".opencode");
  await fs.writeFile(path.join(open, "commands", "aind-old.md"), "old", "utf8");
  await fs.mkdir(path.join(open, "skills", "aind-old"), { recursive: true });
  await fs.writeFile(path.join(open, "skills", "aind-old", "SKILL.md"), "old", "utf8");
  await fs.writeFile(path.join(open, "skills", "_shared", "old.md"), "old", "utf8");
  await fs.mkdir(path.join(open, "skills", "my-tool"), { recursive: true });
  await fs.writeFile(path.join(open, "skills", "my-tool", "SKILL.md"), "mine", "utf8");

  const plan = await buildUpdatePlan({ repoRoot: repo, targetDir: project });
  assert.ok(plan.stale.some((item) => item.label === "command aind-old.md"));
  assert.ok(plan.stale.some((item) => item.label === "skill aind-old/"));
  assert.ok(plan.stale.some((item) => item.label === "_shared/old.md"));
  await applyUpdate(plan);

  await assert.rejects(fs.access(path.join(open, "commands", "aind-old.md")));
  await assert.rejects(fs.access(path.join(open, "skills", "aind-old")));
  await assert.rejects(fs.access(path.join(open, "skills", "_shared", "old.md")));
  assert.equal(await fs.readFile(path.join(open, "skills", "my-tool", "SKILL.md"), "utf8"), "mine");
  await cleanup(root);
});

test("声明面 backfill 与机器面 gitkeep", async () => {
  const { root, repo, project } = await setupInstalled();
  const open = path.join(project, ".opencode");
  await fs.writeFile(path.join(open, "aindops.yaml"), "foo: bar\n", "utf8");
  await fs.rm(path.join(open, "machines", ".gitkeep"), { force: true });

  const plan = await buildUpdatePlan({ repoRoot: repo, targetDir: project });
  assert.equal(plan.declaration.action, "backfill");
  assert.equal(plan.machines.action, "gitkeep");
  await applyUpdate(plan);
  assert.ok((await fs.readFile(path.join(open, "aindops.yaml"), "utf8")).includes("idle_days"));
  await fs.access(path.join(open, "machines", ".gitkeep"));
  await cleanup(root);
});

test("旧名声明面兼容读：andops.yaml 迁移写 aindops.yaml 并移除旧件（告警）", async () => {
  const { root, repo, project } = await setupInstalled();
  const open = path.join(project, ".opencode");
  await fs.rm(path.join(open, "aindops.yaml"), { force: true });
  await fs.writeFile(path.join(open, "andops.yaml"), "foo: bar\n", "utf8");

  const plan = await buildUpdatePlan({ repoRoot: repo, targetDir: project });
  assert.equal(plan.declaration.action, "backfill");
  assert.ok(plan.declaration.legacyPath && plan.declaration.legacyPath.endsWith("andops.yaml"));
  await applyUpdate(plan);
  assert.ok((await fs.readFile(path.join(open, "aindops.yaml"), "utf8")).includes("idle_days"));
  await assert.rejects(fs.access(path.join(open, "andops.yaml")));
  await cleanup(root);
});

test("声明面旧名识别：无新名时 manifest 宿主目录回退命中旧 andops.yaml", async () => {
  const { root, repo, project } = await setupInstalled();
  const open = path.join(project, ".opencode");
  await fs.writeFile(path.join(open, "andops.yaml"), "foo: bar\n", "utf8");
  const plan = await buildUpdatePlan({ repoRoot: repo, targetDir: project });
  assert.equal(path.dirname(plan.declaration.targetPath), open);
  assert.equal(path.basename(plan.declaration.targetPath), "aindops.yaml");
  await cleanup(root);
});

test("源仓库 init：AGENTS 跳过，manifest 哈希为 null", async () => {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  await makeFakeRepo(repo);
  await deployInit({ repoRoot: repo, targetDir: repo, yes: true });
  assert.equal((await readManifest(repo)).manifest.agentsMdSha256, null);
  await cleanup(root);
});

test("项目层脚手架：建 norms/project 与说明，且不写规范正文", async () => {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  await makeFakeRepo(repo);
  await fs.mkdir(project, { recursive: true });

  const lines = await deployProjectNormDir({ repoRoot: repo, targetDir: project, yes: true });
  assert.ok(lines.some((line) => line.includes("已创建")));
  const readme = path.join(project, "norms", "project", "README.md");
  assert.ok(await fs.readFile(readme, "utf8"));
  const again = await deployProjectNormDir({ repoRoot: repo, targetDir: project, yes: true });
  assert.ok(again.some((line) => line.includes("已存在")));
  await cleanup(root);
});

test("存量副本迁移：未改删除、已改迁入项目层、基线退役", async () => {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  await makeFakeRepo(repo);
  const seedDir = path.join(repo, "cli", "templates", "norms", "team");
  await fs.mkdir(seedDir, { recursive: true });
  await fs.writeFile(path.join(seedDir, "AGENTS-code-ts.md"), "# ts default\n", "utf8");

  const defaultsDir = path.join(project, "norms", "defaults");
  const businessDir = path.join(project, "norms", "business");
  await fs.mkdir(defaultsDir, { recursive: true });
  await fs.mkdir(businessDir, { recursive: true });
  await fs.writeFile(path.join(defaultsDir, "code-ts.md"), "# ts default\n", "utf8");
  await fs.writeFile(path.join(businessDir, "AGENTS-feishu.md"), "# 本项目改了飞书约定\n", "utf8");

  const plan = await planNormMigration(repo, project);
  const deleted = plan.items.filter((item) => item.action === "delete").map((item) => item.from);
  const moved = plan.items.filter((item) => item.action === "move");
  assert.ok(deleted.some((p) => p.endsWith(path.join("defaults", "code-ts.md"))));
  assert.ok(moved.some((item) => item.from.endsWith(path.join("business", "AGENTS-feishu.md"))));

  const actions = await applyNormMigration(project, plan);
  assert.ok(actions.length > 0);
  assert.equal(await fs.stat(defaultsDir).catch(() => null), null);
  assert.equal(await fs.stat(businessDir).catch(() => null), null);
  const migrated = path.join(project, "norms", "project", "AGENTS-feishu.md");
  assert.equal(await fs.readFile(migrated, "utf8"), "# 本项目改了飞书约定\n");

  const second = await planNormMigration(repo, project);
  assert.equal(second.items.filter((item) => item.action === "move" || item.action === "delete").length, 0);
  await cleanup(root);
});
