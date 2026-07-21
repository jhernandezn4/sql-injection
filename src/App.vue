<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand-mark"><span></span><span></span><span></span></div>
      <h1>Casos y Pruebas SQL Injection</h1>
      
    </header>

    <main class="container">
      <section class="cases-section">
        <p class="eyebrow">CASOS DE PRUEBA</p>
        <div class="case-tabs" role="tablist" aria-label="Casos SQL Injection">
          <button
            v-for="example in examples"
            :key="example.id"
            type="button"
            role="tab"
            class="case-tab"
            :class="[example.kind, { active: selectedId === example.id }]"
            :aria-selected="selectedId === example.id"
            @click="selectExample(example.id)"
          >
            <span class="tab-status">{{ example.kind === "danger" ? "VULNERABLE" : "SEGURO" }}</span>
            <strong>{{ example.name }}</strong>
            <small>{{ example.description }}</small>
          </button>
        </div>
      </section>

      <div class="main-grid">
        <section class="card form-card">
          <div class="card-heading">
            <p class="eyebrow blue">FORMULARIO</p>
            <h2>{{ selectedExample.name }}</h2>
            <p class="card-description">{{ selectedExample.explanation }}</p>
          </div>

          <label for="user">Usuario</label>
          <input id="user" v-model="form.user" class="field" autocomplete="off" @input="clearResults" />
          <label for="password">Contraseña</label>
          <input id="password" v-model="form.password" class="field" type="text" autocomplete="off" @input="clearResults" />

          <div class="action-row" v-if="false">
            <button class="action-button vulnerable" type="button" :disabled="loading" @click="runMode('vulnerable')">Probar vulnerable</button>
            <button class="action-button secure" type="button" :disabled="loading" @click="runMode('secure')">Probar seguro</button>
          </div>
          <button class="compare-button" type="button" :disabled="loading" @click="compareModes">
            {{ loading ? "Ejecutando..." : "Ingresar" }}
          </button>

          <div class="form-note">
            <strong>Datos cargados automáticamente</strong>
            <span>Los campos cambian al seleccionar otro caso.</span>
          </div>
        </section>

        <section class="card detail-card">
          <div class="detail-header">
            <div>
              <p class="eyebrow blue">DETALLE DE LA PRUEBA</p>
              <h2>Consulta y respuesta</h2>
            </div>
            <div class="detail-tabs" role="tablist">
              <button type="button" role="tab" :class="{ active: detailTab === 'result' }" @click="detailTab = 'result'">Resultado</button>
              <button type="button" role="tab" :class="{ active: detailTab === 'explanation' }" @click="detailTab = 'explanation'">Explicación</button>
            </div>
          </div>

          <div v-if="detailTab === 'result'" class="result-content">
            <div v-if="comparison" class="results-grid">
              <article v-for="result in comparison" :key="result.mode" class="result-card" :class="result.mode">
                <div class="result-top">
                  <span class="mode-badge">{{ result.mode === "vulnerable" ? "VULNERABLE" : "SEGURO" }}</span>
                  <span class="result-state" :class="{ success: result.ok }">{{ result.ok ? "COINCIDENCIA" : "SIN COINCIDENCIAS" }}</span>
                </div>
                <p class="result-label">SQL ejecutado</p>
                <pre class="executed-sql">{{ result.query }}</pre>
                <p v-if="result.params" class="params">Parámetros: <code>{{ formatParams(result.params) }}</code></p>
                <div class="returned-box">
                  <div><span>Resultado devuelto</span><strong>{{ result.rowsReturned ?? 0 }} fila{{ result.rowsReturned === 1 ? "" : "s" }}</strong></div>
                  <pre>{{ JSON.stringify(result.records || (result.record ? [result.record] : []), null, 2) }}</pre>
                </div>
                <p class="result-message">{{ result.message }}</p>
                <p v-if="result.errorCode" class="error-line">{{ result.errorCode }}</p>
              </article>
            </div>
            <div v-else class="empty-result">
              <strong>Sin resultados todavía</strong>
              <span>Ejecuta una prueba para ver el SQL y la respuesta de la base de datos.</span>
            </div>
          </div>

          <div v-else class="explanation-content">
            <div class="explanation-lead">
              <strong>{{ selectedExample.reason }}</strong>
              <div class="step-list"><span v-for="(step, index) in selectedExample.steps" :key="step"><b>{{ index + 1 }}</b>{{ step }}</span></div>
            </div>
            <div class="query-explanation-grid">
              <div class="query-example vulnerable-query">
                <p>VULNERABLE</p>
                <pre>{{ vulnerablePreview }}</pre>
                <span>El dato se mezcla con el código SQL.</span>
              </div>
              <div class="query-example secure-query">
                <p>SEGURO</p>
                <pre>{{ safeQuery }}</pre>
                <span>El dato viaja separado como parámetro.</span>
              </div>
            </div>
            <div class="key-message">Entrada del usuario <b>no es</b> código SQL.</div>
          </div>
        </section>
      </div>

      
    </main>
  </div>
</template>

<script>
const examples = [
  {
    id: "bypass",
    name: "Bypass de autenticación",
    description: "OR verdadero + comentario",
    kind: "danger",
    user: "admin' OR '1'='1' -- ",
    password: "cualquier texto",
    explanation: "La entrada cambia la condición WHERE y deja la contraseña fuera de la evaluación.",
    reason: "La consulta deja de preguntar por una contraseña válida y puede devolver los usuarios encontrados.",
    steps: ["cierra usuario", "OR hace true", "comenta password"],
  },
  {
    id: "ignore-password",
    name: "Ignorar contraseña",
    description: "Cierra el usuario y comenta",
    kind: "danger",
    user: "ana' -- ",
    password: "contraseña incorrecta",
    explanation: "Un usuario conocido puede ser encontrado sin evaluar el campo de contraseña.",
    reason: "El comentario convierte el fragmento AND password_demo=... en texto ignorado por MySQL.",
    steps: ["cierra usuario", "inicia comentario", "omite password"],
  },
  {
    id: "always-false",
    name: "Condición falsa",
    description: "La consulta no devuelve filas",
    kind: "danger",
    user: "admin' AND '1'='2' -- ",
    password: "cualquier texto",
    explanation: "Muestra que una condición falsa no produce coincidencias.",
    reason: "Aunque el texto entra como SQL, '1'='2' siempre es falso y la consulta no encuentra usuarios.",
    steps: ["cierra usuario", "AND exige false", "no hay filas"],
  },
  {
    id: "normal",
    name: "Credenciales normales",
    description: "Entrada válida de laboratorio",
    kind: "safe",
    user: "ana",
    password: "secreto",
    explanation: "Caso base con datos normales que funcionan en ambos modos.",
    reason: "No contiene sintaxis SQL especial; la entrada se interpreta como dato.",
    steps: ["usuario válido", "password válida", "hay coincidencia"],
  },
  {
    id: "apostrophe",
    name: "Apóstrofe como dato",
    description: "O'Connor funciona correctamente",
    kind: "safe",
    user: "O'Connor",
    password: "segura",
    explanation: "Un carácter especial legítimo no debe romper una consulta parametrizada.",
    reason: "La ruta segura envía el apóstrofe como valor y no como parte de la instrucción SQL.",
    steps: ["apóstrofe legítimo", "se envía como parámetro", "hay coincidencia"],
  },
];

function buildVulnerableQuery(user, password) {
  return `SELECT id, usuario, rol FROM usuarios WHERE usuario='${user}' AND password_demo='${password}' LIMIT 1`;
}

export default {
  data() {
    const initial = examples[0];
    return {
      examples,
      selectedId: initial.id,
      detailTab: "result",
      form: { user: initial.user, password: initial.password },
      comparison: null,
      loading: false,
    };
  },
  computed: {
    selectedExample() {
      return this.examples.find((example) => example.id === this.selectedId) || this.examples[0];
    },
    vulnerablePreview() {
      return buildVulnerableQuery(this.form.user, this.form.password);
    },
    safeQuery() {
      return "SELECT id, usuario, rol FROM usuarios WHERE usuario=? AND password_demo=? LIMIT 1";
    },
    safeParams() {
      return `[${JSON.stringify(this.form.user)}, ${JSON.stringify(this.form.password)}]`;
    },
  },
  methods: {
    selectExample(id) {
      const example = this.examples.find((item) => item.id === id);
      if (!example) return;
      this.selectedId = id;
      this.form.user = example.user;
      this.form.password = example.password;
      this.comparison = null;
      this.detailTab = "result";
    },
    clearResults() {
      this.comparison = null;
    },
    formatParams(params) {
      return JSON.stringify(params);
    },
    async runMode(mode) {
      this.loading = true;
      this.detailTab = "result";
      try {
        const response = await fetch(`/api/login/${mode}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(this.form),
        });
        this.comparison = [await response.json()];
      } catch (_error) {
        this.comparison = [{ mode, ok: false, rowsReturned: 0, query: "No se pudo consultar la API.", message: "¿Está iniciado Docker?" }];
      } finally {
        this.loading = false;
      }
    },
    async compareModes() {
      this.loading = true;
      this.detailTab = "result";
      try {
        const createRequest = () => ({
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(this.form),
        });
        const [vulnerable, secure] = await Promise.all([
          fetch("/api/login/vulnerable", createRequest()).then((response) => response.json()),
          fetch("/api/login/secure", createRequest()).then((response) => response.json()),
        ]);
        this.comparison = [vulnerable, secure];
      } catch (_error) {
        this.comparison = [{ mode: "secure", ok: false, rowsReturned: 0, query: "No se pudo consultar la API.", message: "¿Está iniciado Docker?" }];
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>
