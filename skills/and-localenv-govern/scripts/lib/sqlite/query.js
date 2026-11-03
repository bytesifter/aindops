#!/usr/bin/env node
/**
 * @component: and-localenv-govern/scripts/lib/sqlite/query
 * @desc:      sqlite 访问器 helper（node / bun 运行时共用）——SQL 以 base64
 *              传入 argv，结果以单行 JSON 写 stdout；只读查询走 readOnly 连接，
 *              写入先设 busy_timeout（不重试、不停服务）。
 * @type:      impl
 *
 * 用法：
 *   node query.js query  <db> <sql-base64> [params-base64]
 *   node query.js exec   <db> <sql-base64> [params-base64]
 *   node query.js script <db> <sql-file>
 *
 * 参数（params-base64）：位置参数数组 JSON 的 base64（UTF-8），例如
 * `WyJhIiwxXQ==` 表示 ["a", 1]；对应 SQL 中的 `?` 占位符。缺失按空数组处理。
 * SQL 与参数都走 base64 / 文件路径，是因为 PowerShell 5.1 传原生参数时会吞掉
 * 双引号、经管道传 stdin 又会套一层控制台编码——两者都会静默改写 SQL（实测
 * `'["x"]'` → `[x]`）。base64 是唯一不依赖宿主编码的传参形态。
 *
 * 输出：
 *   query  → 行对象数组（JSON）
 *   exec   → {"changes": <n>}
 *   script → {"changes": 0}（多语句脚本，不回传影响行数）
 *   失败   → {"error": "<message>", "busy": <bool>}，退出码 1
 *
 * 运行时选择：优先 `node:sqlite`（node ≥ 22.5）；该内置模块不可用时，
 * 在 bun 下退回 `bun:sqlite`。两者 API 差异只在本文件内消化。
 */
"use strict";

const fs = require("node:fs");

function decodeBase64(value) {
  return Buffer.from(String(value || ""), "base64").toString("utf8");
}

function isBusy(message) {
  const text = String(message || "").toLowerCase();
  return text.includes("database is locked") || text.includes("busy") || text.includes("sqlite_busy");
}

function createNodeAccessor(file, readonly) {
  const { DatabaseSync } = require("node:sqlite");
  const open = () => {
    const db = new DatabaseSync(file, { readOnly: readonly });
    if (!readonly) {
      db.exec("PRAGMA busy_timeout = 5000");
    }
    return db;
  };
  return {
    runtime: "node:sqlite",
    all(sql, params) {
      const db = open();
      try {
        return db.prepare(sql).all(...params);
      } finally {
        db.close();
      }
    },
    run(sql, params) {
      const db = open();
      try {
        const info = db.prepare(sql).run(...params);
        return Number(info && info.changes ? info.changes : 0);
      } finally {
        db.close();
      }
    },
    script(sql) {
      const db = open();
      try {
        db.exec(sql);
        return 0;
      } finally {
        db.close();
      }
    },
  };
}

function createBunAccessor(file, readonly) {
  const { Database } = require("bun:sqlite");
  const open = () => {
    const db = new Database(file, { readonly: readonly });
    if (!readonly) {
      db.run("PRAGMA busy_timeout = 5000");
    }
    return db;
  };
  return {
    runtime: "bun:sqlite",
    all(sql, params) {
      const db = open();
      try {
        return db.query(sql).all(...params);
      } finally {
        db.close();
      }
    },
    run(sql, params) {
      const db = open();
      try {
        const info = db.query(sql).run(...params);
        return Number(info && info.changes ? info.changes : 0);
      } finally {
        db.close();
      }
    },
    script(sql) {
      const db = open();
      try {
        db.exec(sql);
        return 0;
      } finally {
        db.close();
      }
    },
  };
}

function createAccessor(file, readonly) {
  try {
    return createNodeAccessor(file, readonly);
  } catch (error) {
    if (typeof Bun === "undefined") {
      throw error;
    }
    return createBunAccessor(file, readonly);
  }
}

function fail(payload) {
  process.stdout.write(JSON.stringify(payload) + "\n");
  return 1;
}

function main() {
  const [mode, file, sqlArg, paramsB64] = process.argv.slice(2);
  if (!mode || !file || !sqlArg) {
    return fail({ error: "用法：query.js <mode> <db> <sql-base64|sql-file> [params-base64]", busy: false });
  }

  let params = [];
  if (paramsB64 && paramsB64.trim() !== "") {
    try {
      const parsed = JSON.parse(decodeBase64(paramsB64));
      if (Array.isArray(parsed)) {
        params = parsed;
      }
    } catch {
      return fail({ error: "参数不是合法 JSON 数组（base64）", busy: false });
    }
  }

  if (mode !== "query" && mode !== "exec" && mode !== "script") {
    return fail({ error: "未知模式：" + mode, busy: false });
  }

  let sql;
  if (mode === "script") {
    try {
      sql = fs.readFileSync(sqlArg, "utf8");
    } catch (error) {
      return fail({ error: "回滚脚本不可读：" + (error && error.message ? error.message : String(error)), busy: false });
    }
  } else {
    try {
      sql = decodeBase64(sqlArg);
    } catch {
      return fail({ error: "SQL 不是合法 base64", busy: false });
    }
  }

  const readonly = mode === "query";

  try {
    const accessor = createAccessor(file, readonly);
    let payload;
    if (mode === "query") {
      payload = accessor.all(sql, params);
    } else if (mode === "exec") {
      payload = { changes: accessor.run(sql, params) };
    } else {
      accessor.script(sql);
      payload = { changes: 0 };
    }
    process.stdout.write(JSON.stringify(payload) + "\n");
    return 0;
  } catch (error) {
    const message = error && error.message ? error.message : String(error);
    return fail({ error: message, busy: isBusy(message) });
  }
}

process.exitCode = main();
