"""
Servidor Flask — entry point da aplicação web.
Fase 1: recebe .java + descrição → gera teste JUnit via LLM.
"""

import os
from flask import Flask, request, jsonify, render_template_string
from src.parser.java_parser import parse_java_service
from src.prompt.prompt_builder import build_prompt, SYSTEM_PROMPT
from src.llm.client import generate_test

app = Flask(__name__)

# Lê a chave da variável de ambiente (nunca hardcode em código)
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")


# ─── HTML da interface (servido inline para Fase 1 sem templates separados) ───

HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>TestGen — Gerador de Testes JUnit com IA</title>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Syne:wght@400;600;700&display=swap" rel="stylesheet"/>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    :root {
      --bg: #0e0f11;
      --surface: #16181c;
      --surface2: #1e2128;
      --border: #2a2d35;
      --accent: #7ee8a2;
      --accent2: #5bc4f5;
      --text: #e8eaf0;
      --muted: #6b7280;
      --error: #f87171;
      --font-head: 'Syne', sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
      --radius: 10px;
    }

    body {
      background: var(--bg);
      color: var(--text);
      font-family: var(--font-mono);
      min-height: 100vh;
      padding: 2rem 1rem;
    }

    .container {
      max-width: 1100px;
      margin: 0 auto;
    }

    header {
      text-align: center;
      margin-bottom: 3rem;
    }

    header h1 {
      font-family: var(--font-head);
      font-size: 2.4rem;
      font-weight: 700;
      letter-spacing: -0.03em;
      background: linear-gradient(135deg, var(--accent), var(--accent2));
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }

    header p {
      color: var(--muted);
      font-size: 0.85rem;
      margin-top: 0.5rem;
    }

    .badge {
      display: inline-block;
      background: var(--surface2);
      border: 1px solid var(--border);
      border-radius: 99px;
      font-size: 0.72rem;
      padding: 3px 12px;
      color: var(--accent);
      margin-bottom: 1rem;
      letter-spacing: 0.08em;
    }

    .grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 1.5rem;
    }

    @media (max-width: 720px) { .grid { grid-template-columns: 1fr; } }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 1.5rem;
    }

    .card-label {
      font-family: var(--font-head);
      font-size: 0.75rem;
      font-weight: 600;
      letter-spacing: 0.1em;
      color: var(--muted);
      text-transform: uppercase;
      margin-bottom: 0.75rem;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .dot {
      width: 7px; height: 7px;
      border-radius: 50%;
      background: var(--accent);
      display: inline-block;
    }

    .dot.blue { background: var(--accent2); }

    textarea, input[type="text"], input[type="password"] {
      width: 100%;
      background: var(--surface2);
      border: 1px solid var(--border);
      border-radius: 8px;
      color: var(--text);
      font-family: var(--font-mono);
      font-size: 0.8rem;
      padding: 0.85rem 1rem;
      outline: none;
      resize: vertical;
      transition: border-color 0.2s;
      line-height: 1.6;
    }

    textarea:focus, input:focus {
      border-color: var(--accent);
    }

    #java-code { min-height: 320px; }
    #user-description { min-height: 110px; }

    .method-select-wrap {
      margin-top: 1rem;
    }

    select {
      width: 100%;
      background: var(--surface2);
      border: 1px solid var(--border);
      border-radius: 8px;
      color: var(--text);
      font-family: var(--font-mono);
      font-size: 0.8rem;
      padding: 0.75rem 1rem;
      outline: none;
      cursor: pointer;
    }

    .api-row {
      display: flex;
      gap: 0.75rem;
      align-items: center;
      margin-bottom: 1.5rem;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 1rem 1.5rem;
    }

    .api-row label {
      font-size: 0.78rem;
      color: var(--muted);
      white-space: nowrap;
    }

    .btn {
      display: block;
      width: 100%;
      padding: 1rem;
      margin-top: 1.5rem;
      background: var(--accent);
      color: #0a0c0e;
      font-family: var(--font-head);
      font-size: 1rem;
      font-weight: 700;
      border: none;
      border-radius: var(--radius);
      cursor: pointer;
      letter-spacing: 0.02em;
      transition: opacity 0.2s, transform 0.1s;
    }

    .btn:hover { opacity: 0.9; }
    .btn:active { transform: scale(0.99); }
    .btn:disabled { opacity: 0.4; cursor: not-allowed; }

    .output-section {
      margin-top: 2rem;
      display: none;
    }

    .output-section.visible { display: block; }

    .output-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 0.75rem;
    }

    .copy-btn {
      font-family: var(--font-mono);
      font-size: 0.75rem;
      background: var(--surface2);
      border: 1px solid var(--border);
      color: var(--accent);
      padding: 5px 14px;
      border-radius: 6px;
      cursor: pointer;
      transition: background 0.15s;
    }

    .copy-btn:hover { background: var(--border); }

    .code-output {
      background: var(--surface2);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 1.25rem;
      font-family: var(--font-mono);
      font-size: 0.78rem;
      line-height: 1.7;
      overflow-x: auto;
      white-space: pre;
      color: #c9d1d9;
      max-height: 520px;
      overflow-y: auto;
    }

    .meta-row {
      display: flex;
      gap: 1.5rem;
      margin-top: 0.75rem;
    }

    .meta-item {
      font-size: 0.72rem;
      color: var(--muted);
    }

    .meta-item span { color: var(--accent2); }

    .error-box {
      background: #1f0f0f;
      border: 1px solid var(--error);
      border-radius: var(--radius);
      padding: 1rem 1.25rem;
      color: var(--error);
      font-size: 0.82rem;
      margin-top: 1.5rem;
      display: none;
    }

    .error-box.visible { display: block; }

    .spinner {
      display: inline-block;
      width: 14px; height: 14px;
      border: 2px solid rgba(0,0,0,0.3);
      border-top-color: #0a0c0e;
      border-radius: 50%;
      animation: spin 0.7s linear infinite;
      margin-right: 8px;
      vertical-align: middle;
    }

    @keyframes spin { to { transform: rotate(360deg); } }

    .parsed-info {
      background: var(--surface2);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 0.85rem 1rem;
      font-size: 0.75rem;
      color: var(--muted);
      margin-top: 0.75rem;
      display: none;
      line-height: 1.6;
    }

    .parsed-info.visible { display: block; }
    .parsed-info strong { color: var(--accent); }
  </style>
</head>
<body>
<div class="container">

  <header>
    <div class="badge">FASE 1 · TCC UNIPAMPA</div>
    <h1>TestGen</h1>
    <p>Geração de testes JUnit para camada Service com Inteligência Artificial</p>
  </header>

  <div class="api-row">
    <label>🔑 Anthropic API Key</label>
    <input type="password" id="api-key" placeholder="sk-ant-..." style="flex:1; resize:none;"/>
  </div>

  <div class="grid">
    <!-- Coluna esquerda: código Java -->
    <div class="card">
      <div class="card-label"><span class="dot"></span>Código Java — Service</div>
      <textarea id="java-code" placeholder="Cole aqui o código da sua classe Service...

Exemplo:
@Service
public class PagamentoService {

    @Autowired
    private PagamentoRepository pagamentoRepository;

    public boolean processar(Pagamento p) {
        if (p.getValor() <= 0) return false;
        return pagamentoRepository.save(p) != null;
    }
}"></textarea>

      <div class="method-select-wrap" id="method-wrap" style="display:none">
        <div class="card-label" style="margin-top:1rem"><span class="dot blue"></span>Método a testar</div>
        <select id="method-select">
          <option value="">— todos os métodos públicos —</option>
        </select>
      </div>

      <div class="parsed-info" id="parsed-info"></div>
    </div>

    <!-- Coluna direita: descrição + botão -->
    <div class="card">
      <div class="card-label"><span class="dot blue"></span>Comportamento esperado</div>
      <textarea id="user-description" placeholder="Descreva em linguagem natural o que o teste deve validar.

Exemplos:
• deve retornar false quando o valor do pagamento for zero ou negativo
• deve lançar exceção quando o cliente não for encontrado
• deve chamar o repository apenas uma vez ao processar pagamento válido"></textarea>

      <button class="btn" id="generate-btn" onclick="generateTest()">
        Gerar Teste JUnit
      </button>
    </div>
  </div>

  <!-- Erro -->
  <div class="error-box" id="error-box"></div>

  <!-- Output -->
  <div class="output-section" id="output-section">
    <div class="output-header">
      <div class="card-label" style="margin:0"><span class="dot"></span>Teste gerado</div>
      <button class="copy-btn" onclick="copyCode()">Copiar código</button>
    </div>
    <div class="code-output" id="code-output"></div>
    <div class="meta-row">
      <div class="meta-item">Tokens de entrada: <span id="tokens-in">—</span></div>
      <div class="meta-item">Tokens de saída: <span id="tokens-out">—</span></div>
    </div>
  </div>

</div>

<script>
  const javaCodeEl = document.getElementById('java-code');
  const methodWrap = document.getElementById('method-wrap');
  const methodSelect = document.getElementById('method-select');
  const parsedInfo = document.getElementById('parsed-info');

  // Parse ao digitar código (com debounce)
  let parseTimer;
  javaCodeEl.addEventListener('input', () => {
    clearTimeout(parseTimer);
    parseTimer = setTimeout(() => previewParse(), 600);
  });

  async function previewParse() {
    const code = javaCodeEl.value.trim();
    if (code.length < 50) {
      methodWrap.style.display = 'none';
      parsedInfo.classList.remove('visible');
      return;
    }

    try {
      const res = await fetch('/parse', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code })
      });
      const data = await res.json();

      if (data.success) {
        // Popula select de métodos
        methodSelect.innerHTML = '<option value="">— todos os métodos públicos —</option>';
        data.methods.forEach(m => {
          const opt = document.createElement('option');
          opt.value = m.name;
          opt.textContent = `${m.return_type} ${m.name}(${m.params})`;
          methodSelect.appendChild(opt);
        });
        methodWrap.style.display = 'block';

        // Info resumida
        const depsText = data.dependencies.length
          ? `<strong>Dependências (Mockito):</strong> ${data.dependencies.join(', ')}`
          : 'Sem dependências detectadas';
        parsedInfo.innerHTML = `<strong>Classe:</strong> ${data.class_name} &nbsp;|&nbsp; ${depsText}`;
        parsedInfo.classList.add('visible');
      }
    } catch(e) {}
  }

  async function generateTest() {
    const code = javaCodeEl.value.trim();
    const description = document.getElementById('user-description').value.trim();
    const apiKey = document.getElementById('api-key').value.trim();
    const method = methodSelect.value;

    if (!code) { showError('Cole o código Java da classe Service.'); return; }
    if (!description) { showError('Descreva o comportamento esperado.'); return; }
    if (!apiKey) { showError('Informe sua API Key da Anthropic.'); return; }

    const btn = document.getElementById('generate-btn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span>Gerando teste...';
    hideError();
    document.getElementById('output-section').classList.remove('visible');

    try {
      const res = await fetch('/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code, description, api_key: apiKey, method })
      });
      const data = await res.json();

      if (data.success) {
        document.getElementById('code-output').textContent = data.code;
        document.getElementById('tokens-in').textContent = data.input_tokens;
        document.getElementById('tokens-out').textContent = data.output_tokens;
        document.getElementById('output-section').classList.add('visible');
      } else {
        showError(data.error);
      }
    } catch(e) {
      showError('Erro de conexão com o servidor.');
    } finally {
      btn.disabled = false;
      btn.innerHTML = 'Gerar Teste JUnit';
    }
  }

  function showError(msg) {
    const el = document.getElementById('error-box');
    el.textContent = '⚠ ' + msg;
    el.classList.add('visible');
  }

  function hideError() {
    document.getElementById('error-box').classList.remove('visible');
  }

  function copyCode() {
    const code = document.getElementById('code-output').textContent;
    navigator.clipboard.writeText(code).then(() => {
      const btn = document.querySelector('.copy-btn');
      btn.textContent = 'Copiado ✓';
      setTimeout(() => btn.textContent = 'Copiar código', 2000);
    });
  }
</script>
</body>
</html>"""


# ─── Rotas ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/parse", methods=["POST"])
def parse_endpoint():
    """Parseia o código Java e retorna informações estruturais para preview na UI."""
    data = request.get_json()
    code = data.get("code", "")

    try:
        info = parse_java_service(code)
        return jsonify({
            "success": True,
            "class_name": info.class_name,
            "methods": [
                {
                    "name": m.name,
                    "return_type": m.return_type,
                    "params": ", ".join(f"{p['type']} {p['name']}" for p in m.parameters)
                }
                for m in info.methods
            ],
            "dependencies": [
                dep["type"]
                for dep in info.injected_dependencies
                if dep["is_injected"]
            ]
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route("/generate", methods=["POST"])
def generate_endpoint():
    """Gera o teste JUnit via LLM."""
    data = request.get_json()
    code = data.get("code", "")
    description = data.get("description", "")
    api_key = data.get("api_key", "") or ANTHROPIC_API_KEY
    method = data.get("method", None)

    if not code or not description:
        return jsonify({"success": False, "error": "Código e descrição são obrigatórios."})

    if not api_key:
        return jsonify({"success": False, "error": "API Key não configurada."})

    try:
        class_info = parse_java_service(code)
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)})

    prompt = build_prompt(class_info, description, selected_method=method or None)
    result = generate_test(SYSTEM_PROMPT, prompt, api_key)

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
