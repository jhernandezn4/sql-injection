const express = require("express");
const path = require("path");
const mysql = require("mysql2/promise");

const app = express();
const port = Number(process.env.PORT || 3000);
const distPath = path.join(__dirname, "dist");

const pool = mysql.createPool({
  host: process.env.DB_HOST || "127.0.0.1",
  port: Number(process.env.DB_PORT || 3306),
  database: process.env.DB_NAME || "sql_lab",
  user: process.env.DB_USER || "sql_lab",
  password: process.env.DB_PASSWORD || "laboratorio_app",
  waitForConnections: true,
  connectionLimit: 5,
  queueLimit: 0,
});

app.use(express.json({ limit: "10kb" }));

function getCredentials(req) {
  const user = typeof req.body?.user === "string" ? req.body.user : "";
  const password = typeof req.body?.password === "string" ? req.body.password : "";
  return { user, password };
}

function buildVulnerableQuery(user, password) {
  // Intencionalmente vulnerable: solo para este laboratorio local.
  return `SELECT id, usuario, rol FROM usuarios WHERE usuario='${user}' AND password_demo='${password}' LIMIT 1`;
}

const safeQuery = "SELECT id, usuario, rol FROM usuarios WHERE usuario=? AND password_demo=? LIMIT 1";

function responseFor(mode, query, params, rows) {
  const account = rows[0] || null;
  return {
    ok: Boolean(account),
    mode,
    query,
    params,
    rowsReturned: rows.length,
    records: rows.map((row) => ({ usuario: row.usuario, rol: row.rol })),
    record: account ? { usuario: account.usuario, rol: account.rol } : null,
    message: account ? "La consulta devolvió un usuario." : "La consulta no devolvió coincidencias.",
  };
}

app.get("/api/health", async (_req, res) => {
  try {
    await pool.query("SELECT 1");
    res.json({ ok: true, database: "connected" });
  } catch (_error) {
    res.status(503).json({ ok: false, database: "unavailable" });
  }
});

app.post("/api/login/vulnerable", async (req, res) => {
  const { user, password } = getCredentials(req);
  const query = buildVulnerableQuery(user, password);

  try {
    // query() ejecuta la cadena completa construida arriba. No se habilitan múltiples sentencias.
    const [rows] = await pool.query(query);
    res.json(responseFor("vulnerable", query, null, rows));
  } catch (error) {
    console.error("Vulnerable query error:", error.code || error.message);
    res.status(400).json({
      ok: false,
      mode: "vulnerable",
      query,
      params: null,
      rowsReturned: 0,
      records: [],
      record: null,
      message: "La base de datos rechazó la consulta construida.",
      errorCode: error.code || "QUERY_ERROR",
    });
  }
});

app.post("/api/login/secure", async (req, res) => {
  const { user, password } = getCredentials(req);

  try {
    // execute() separa la estructura SQL de los valores recibidos.
    const [rows] = await pool.execute(safeQuery, [user, password]);
    res.json(responseFor("secure", safeQuery, [user, password], rows));
  } catch (error) {
    console.error("Secure query error:", error.code || error.message);
    res.status(500).json({
      ok: false,
      mode: "secure",
      query: safeQuery,
      params: [user, password],
      rowsReturned: 0,
      records: [],
      record: null,
      message: "No fue posible completar la consulta parametrizada.",
      errorCode: error.code || "QUERY_ERROR",
    });
  }
});

app.get("/", (_req, res) => {
  res.set("Cache-Control", "no-store");
  res.sendFile(path.join(distPath, "index.html"));
});

app.use(express.static(distPath));
app.use((req, res, next) => {
  // Solo las rutas de navegación deben recibir index.html; no ocultar errores de assets.
  if (req.method === "GET" && req.accepts("html") && !path.extname(req.path)) {
    res.set("Cache-Control", "no-store");
    return res.sendFile(path.join(distPath, "index.html"));
  }
  return next();
});

app.listen(port, "0.0.0.0", () => {
  console.log(`SQL Injection Lab disponible en http://localhost:${port}`);
});
