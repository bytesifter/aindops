import { test } from "node:test";
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import * as path from "node:path";
import { tempDir, cleanup, makeFakeRepo } from "./helpers.mjs";
import {
  LEGACY_BODY,
  POINTER_MARKER,
  classifyAgents,
  hasPointerMarker,
  isLegacyPointer,
  normalizeContent,
  renderAgentsTemplate,
  sha256,
} from "../dist/agents.js";

function legacyText(projectName, repoPath) {
  return `# ${projectName}\n\n本项目遵循团队规范体系（AINDops）：\n${repoPath}/AGENTS.md\n\n${LEGACY_BODY[1]}\n`;
}

async function setup() {
  const root = await tempDir();
  const repo = path.join(root, "repo");
  const project = path.join(root, "proj");
  await makeFakeRepo(repo);
  await fs.mkdir(project, { recursive: true });
  return { root, repo, project };
}

test("规范化：BOM / CRLF / 尾随空白 / 尾部空行等价同哈希", () => {
  const base = "# Title\n\nbody\n";
  const variants = [
    "\uFEFF# Title\r\n\r\nbody\r\n",
    "# Title   \r\n\r\nbody\t\r\n\r\n\r\n",
    "# Title\n\nbody   \n\n",
  ];
  const expected = normalizeContent(base);
  for (const variant of variants) {
    assert.equal(normalizeContent(variant), expected);
    assert.equal(sha256(variant), sha256(base));
  }
});

test("legacy 判定：标题 / 仓库路径可变，额外正文或缺失正文不通过", () => {
  assert.equal(isLegacyPointer(legacyText("proj", "D:/code/aindops")), true);
  assert.equal(isLegacyPointer(legacyText("renamed", "E:/other/aindops")), true);
  assert.equal(
    isLegacyPointer(legacyText("proj", "https://example.com/aindops")),
    true,
  );
  assert.equal(
    isLegacyPointer(`${legacyText("proj", "D:/code/aindops")}\n额外自定义规范\n`),
    false,
  );
  assert.equal(isLegacyPointer("# proj\n\n本项目遵循团队规范体系（AINDops）：\n"), false);
  assert.equal(isLegacyPointer(`${POINTER_MARKER}\n${legacyText("proj", "D:/x")}`), false);
});

test("render 模板无占位符且含标记", async () => {
  const { root, repo, project } = await setup();
  const rendered = await renderAgentsTemplate(repo, project);
  assert.equal(rendered.includes("{{"), false);
  assert.equal(rendered.split("\n")[0], POINTER_MARKER);
  assert.ok(rendered.includes(path.basename(project)));
  assert.equal(hasPointerMarker(rendered), true);
  await cleanup(root);
});

test("分类：不存在时 create", async () => {
  const { root, repo, project } = await setup();
  const result = await classifyAgents({ repoRoot: repo, targetDir: project, manifestSha: null });
  assert.equal(result.action, "create");
  assert.equal(result.currentSha, null);
  assert.equal(result.sha, sha256(await renderAgentsTemplate(repo, project)));
  await cleanup(root);
});

test("分类：内容等价时 noop", async () => {
  const { root, repo, project } = await setup();
  const rendered = await renderAgentsTemplate(repo, project);
  await fs.writeFile(path.join(project, "AGENTS.md"), rendered.replace(/\n/g, "\r\n"), "utf8");
  const result = await classifyAgents({ repoRoot: repo, targetDir: project, manifestSha: null });
  assert.equal(result.action, "noop");
  assert.equal(result.sha, sha256(rendered));
  await cleanup(root);
});

test("分类：标记 + 哈希匹配时 refresh", async () => {
  const { root, repo, project } = await setup();
  const current = `${POINTER_MARKER}\n# Old Title\n\nbody\n`;
  await fs.writeFile(path.join(project, "AGENTS.md"), current, "utf8");
  const result = await classifyAgents({
    repoRoot: repo,
    targetDir: project,
    manifestSha: sha256(current),
  });
  assert.equal(result.action, "refresh");
  assert.equal(result.sha, sha256(await renderAgentsTemplate(repo, project)));
  await cleanup(root);
});

test("分类：标记 + 哈希不匹配时 blocked 且保留旧哈希", async () => {
  const { root, repo, project } = await setup();
  const current = `${POINTER_MARKER}\n# Mine\n\ncustom\n`;
  await fs.writeFile(path.join(project, "AGENTS.md"), current, "utf8");
  const oldHash = "a".repeat(64);
  const result = await classifyAgents({ repoRoot: repo, targetDir: project, manifestSha: oldHash });
  assert.equal(result.action, "blocked");
  assert.equal(result.sha, oldHash);
  assert.equal(result.content, null);
  await cleanup(root);
});

test("分类：标记但无哈希时 refresh", async () => {
  const { root, repo, project } = await setup();
  await fs.writeFile(path.join(project, "AGENTS.md"), `${POINTER_MARKER}\n# Mine\n`, "utf8");
  const result = await classifyAgents({ repoRoot: repo, targetDir: project, manifestSha: null });
  assert.equal(result.action, "refresh");
  await cleanup(root);
});

test("分类：legacy 指针 refresh，自定义内容 blocked", async () => {
  const { root, repo, project } = await setup();
  const agents = path.join(project, "AGENTS.md");
  await fs.writeFile(agents, legacyText("proj", "D:/code/aindops"), "utf8");
  assert.equal(
    (await classifyAgents({ repoRoot: repo, targetDir: project, manifestSha: null })).action,
    "refresh",
  );

  await fs.writeFile(agents, "# proj\n\n项目自定义规范：必须使用 tabs\n", "utf8");
  const blocked = await classifyAgents({ repoRoot: repo, targetDir: project, manifestSha: null });
  assert.equal(blocked.action, "blocked");
  assert.equal(blocked.sha, null);
  await cleanup(root);
});

test("分类：--force-agents 放行 blocked", async () => {
  const { root, repo, project } = await setup();
  const current = `${POINTER_MARKER}\n# Mine\n\ncustom\n`;
  await fs.writeFile(path.join(project, "AGENTS.md"), current, "utf8");
  const result = await classifyAgents({
    repoRoot: repo,
    targetDir: project,
    manifestSha: "b".repeat(64),
    force: true,
  });
  assert.equal(result.action, "refresh");
  await cleanup(root);
});

test("分类：源仓库 skip 且哈希为 null", async () => {
  const { root, repo } = await setup();
  const result = await classifyAgents({ repoRoot: repo, targetDir: repo, manifestSha: "x" });
  assert.equal(result.action, "skip");
  assert.equal(result.sha, null);
  await cleanup(root);
});
