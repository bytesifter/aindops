#!/usr/bin/env node
// AINDops CLI 入口：加载编译产物 dist/index.js
import("../dist/index.js").catch((err) => {
  console.error("AINDops CLI 加载失败，请先执行 npm run build", err);
  process.exit(1);
});
