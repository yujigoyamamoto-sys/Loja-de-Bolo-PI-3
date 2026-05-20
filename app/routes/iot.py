"""
app/routes/iot.py — Rotas do módulo IoT

Endpoints:
  GET  /api/iot/status          → status do gerenciador em JSON
  GET  /api/iot/stream          → Server-Sent Events (SSE) em tempo real
  POST /api/iot/iniciar         → inicia o gerenciador
  POST /api/iot/parar           → para o gerenciador
  GET  /iot                     → dashboard HTML
"""

import json
import time
from flask import Blueprint, jsonify, Response, render_template_string
from iot.gerenciador import gerenciador

iot_bp = Blueprint('iot', __name__)


# ─────────────────────────────────────────────────────────
# API JSON
# ─────────────────────────────────────────────────────────

@iot_bp.route('/api/iot/status')
def status():
    """Retorna o status atual do módulo IoT em JSON."""
    return jsonify(gerenciador.status())


@iot_bp.route('/api/iot/iniciar', methods=['POST'])
def iniciar():
    gerenciador.iniciar()
    return jsonify({'mensagem': 'Módulo IoT iniciado.', 'rodando': True})


@iot_bp.route('/api/iot/parar', methods=['POST'])
def parar():
    gerenciador.parar()
    return jsonify({'mensagem': 'Módulo IoT parado.', 'rodando': False})


# ─────────────────────────────────────────────────────────
# Server-Sent Events (SSE) — push em tempo real ao browser
# ─────────────────────────────────────────────────────────

@iot_bp.route('/api/iot/stream')
def stream():
    """
    Endpoint SSE: o browser se conecta uma vez e recebe
    atualizações automáticas a cada 3 segundos, sem polling.
    """
    def gerar_eventos():
        while True:
            dados = gerenciador.status()
            yield f'data: {json.dumps(dados)}\n\n'
            time.sleep(3)

    return Response(
        gerar_eventos(),
        mimetype='text/event-stream',
        headers={
            'Cache-Control':  'no-cache',
            'X-Accel-Buffering': 'no'
        }
    )


# ─────────────────────────────────────────────────────────
# Dashboard HTML embutido
# ─────────────────────────────────────────────────────────

DASHBOARD_HTML = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dashboard IoT — Loja de Bolos</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;600&display=swap" rel="stylesheet">
<style>
  :root {
    --bg:       #0d0f14;
    --surface:  #161920;
    --border:   #252830;
    --text:     #e2e8f0;
    --muted:    #64748b;
    --green:    #22c55e;
    --yellow:   #eab308;
    --red:      #ef4444;
    --blue:     #3b82f6;
    --accent:   #f97316;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
    min-height: 100vh;
    padding: 24px;
  }

  /* ── Header ── */
  header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 32px;
    padding-bottom: 16px;
    border-bottom: 1px solid var(--border);
  }
  .logo { display: flex; align-items: center; gap: 12px; }
  .logo-icon {
    width: 40px; height: 40px;
    background: var(--accent);
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 20px;
  }
  .logo-text h1 { font-size: 18px; font-weight: 600; }
  .logo-text p  { font-size: 12px; color: var(--muted); font-family: 'Space Mono', monospace; }
  .status-pill {
    display: flex; align-items: center; gap: 8px;
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 8px 16px; border-radius: 99px;
    font-size: 13px;
  }
  .dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--green);
    animation: pulse 2s infinite;
  }
  .dot.off { background: var(--muted); animation: none; }
  @keyframes pulse {
    0%,100% { opacity: 1; } 50% { opacity: 0.4; }
  }

  /* ── Stats bar ── */
  .stats-bar {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-bottom: 28px;
  }
  .stat-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 20px;
  }
  .stat-label { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; margin-bottom: 6px; }
  .stat-value { font-size: 28px; font-family: 'Space Mono', monospace; font-weight: 700; }
  .stat-value.green  { color: var(--green); }
  .stat-value.yellow { color: var(--yellow); }
  .stat-value.red    { color: var(--red); }
  .stat-value.blue   { color: var(--blue); }

  /* ── Grid de sensores ── */
  .sensors-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 16px;
    margin-bottom: 28px;
  }
  .sensor-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 20px;
    transition: border-color .3s;
    position: relative;
    overflow: hidden;
  }
  .sensor-card.alerta  { border-color: var(--red); }
  .sensor-card.aviso   { border-color: var(--yellow); }
  .sensor-card.normal  { border-color: var(--border); }
  .sensor-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 3px;
    border-radius: 14px 14px 0 0;
  }
  .sensor-card.alerta::before  { background: var(--red); }
  .sensor-card.aviso::before   { background: var(--yellow); }
  .sensor-card.normal::before  { background: var(--green); }

  .sensor-header {
    display: flex; align-items: center;
    justify-content: space-between; margin-bottom: 16px;
  }
  .sensor-name { font-size: 14px; font-weight: 600; }
  .sensor-badge {
    font-size: 10px; font-weight: 700; padding: 3px 10px;
    border-radius: 99px; text-transform: uppercase; letter-spacing: .06em;
  }
  .badge-alerta  { background: rgba(239,68,68,.15);  color: var(--red); }
  .badge-aviso   { background: rgba(234,179,8,.15);  color: var(--yellow); }
  .badge-normal  { background: rgba(34,197,94,.15);  color: var(--green); }

  .sensor-value {
    font-size: 42px; font-family: 'Space Mono', monospace;
    font-weight: 700; line-height: 1; margin-bottom: 6px;
  }
  .sensor-unit { font-size: 18px; color: var(--muted); }
  .sensor-critico {
    font-size: 11px; color: var(--muted);
    margin-bottom: 14px;
  }

  /* Barra de nível */
  .bar-track {
    height: 6px; background: var(--border);
    border-radius: 99px; margin-bottom: 14px; overflow: hidden;
  }
  .bar-fill {
    height: 100%; border-radius: 99px;
    transition: width .8s ease, background .5s;
  }
  .bar-fill.red    { background: var(--red); }
  .bar-fill.yellow { background: var(--yellow); }
  .bar-fill.green  { background: var(--green); }

  /* Mini-gráfico sparkline */
  .sparkline { width: 100%; height: 40px; }
  .sensor-footer {
    display: flex; justify-content: space-between;
    font-size: 11px; color: var(--muted); margin-top: 10px;
  }

  /* ── Alertas ── */
  .section-title {
    font-size: 13px; font-weight: 600;
    text-transform: uppercase; letter-spacing: .1em;
    color: var(--muted); margin-bottom: 12px;
  }
  .alertas-list { display: flex; flex-direction: column; gap: 8px; }
  .alerta-item {
    display: flex; align-items: flex-start; gap: 12px;
    background: var(--surface);
    border: 1px solid rgba(239,68,68,.3);
    border-left: 3px solid var(--red);
    border-radius: 8px;
    padding: 12px 16px;
    animation: slideIn .3s ease;
  }
  @keyframes slideIn {
    from { opacity:0; transform: translateY(-6px); }
    to   { opacity:1; transform: translateY(0); }
  }
  .alerta-icon { font-size: 16px; margin-top: 1px; }
  .alerta-msg  { font-size: 13px; flex: 1; }
  .alerta-time { font-size: 11px; color: var(--muted); font-family: 'Space Mono', monospace; }
  .empty-state {
    text-align: center; color: var(--muted);
    font-size: 13px; padding: 24px;
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 8px;
  }

  /* ── Controles ── */
  .controls { display: flex; gap: 10px; margin-bottom: 28px; }
  .btn {
    padding: 9px 20px; border-radius: 8px; border: none;
    font-family: 'DM Sans', sans-serif; font-size: 13px;
    font-weight: 600; cursor: pointer; transition: opacity .2s;
  }
  .btn:hover { opacity: .85; }
  .btn-start { background: var(--green); color: #000; }
  .btn-stop  { background: var(--red);   color: #fff; }
  .btn-reload { background: var(--surface); color: var(--text); border: 1px solid var(--border); }

  /* Uptime */
  .uptime-tag {
    font-family: 'Space Mono', monospace; font-size: 11px;
    color: var(--muted); margin-left: auto; align-self: center;
  }
</style>
</head>
<body>

<header>
  <div class="logo">
    <div class="logo-icon">🎂</div>
    <div class="logo-text">
      <h1>Dashboard IoT</h1>
      <p>LOJA DE BOLOS — MONITORAMENTO EM TEMPO REAL</p>
    </div>
  </div>
  <div class="status-pill">
    <div class="dot" id="dot"></div>
    <span id="status-txt">Conectando…</span>
  </div>
</header>

<div class="controls">
  <button class="btn btn-start"  onclick="controlar('iniciar')">▶ Iniciar IoT</button>
  <button class="btn btn-stop"   onclick="controlar('parar')">■ Parar IoT</button>
  <button class="btn btn-reload" onclick="location.reload()">↺ Recarregar</button>
  <span class="uptime-tag" id="uptime">—</span>
</div>

<div class="stats-bar">
  <div class="stat-card">
    <div class="stat-label">Sensores ativos</div>
    <div class="stat-value blue"  id="stat-sensores">—</div>
  </div>
  <div class="stat-card">
    <div class="stat-label">Ciclos executados</div>
    <div class="stat-value green" id="stat-ciclos">—</div>
  </div>
  <div class="stat-card">
    <div class="stat-label">Alertas críticos</div>
    <div class="stat-value red"   id="stat-alertas">—</div>
  </div>
  <div class="stat-card">
    <div class="stat-label">Erros de API</div>
    <div class="stat-value yellow" id="stat-erros">—</div>
  </div>
</div>

<div class="sensors-grid" id="sensors-grid"></div>

<div class="section-title">⚠️ Alertas Críticos Recentes</div>
<div class="alertas-list" id="alertas-list"></div>

<script>
// ── Utilitários ──────────────────────────────────────
function classeStatus(s) {
  if (s.em_alerta) return 'alerta';
  if (s.nivel_atual <= s.nivel_critico * 1.5) return 'aviso';
  return 'normal';
}
function badgeStatus(s) {
  if (s.em_alerta) return ['badge-alerta','CRÍTICO'];
  if (s.nivel_atual <= s.nivel_critico * 1.5) return ['badge-aviso','ATENÇÃO'];
  return ['badge-normal','NORMAL'];
}
function corBarra(s) {
  if (s.em_alerta) return 'red';
  if (s.nivel_atual <= s.nivel_critico * 1.5) return 'yellow';
  return 'green';
}
function pct(s) {
  // Para temperatura, mapeia 0–10°C em 0–100%
  if (s.unidade === '°C') return Math.min(100, (s.nivel_atual / 10) * 100);
  return Math.min(100, s.nivel_atual);
}

// ── Sparkline SVG ──────────────────────────────────
function sparkline(historico, cor) {
  if (!historico || historico.length < 2) return '';
  const W = 260, H = 40;
  const min = Math.min(...historico);
  const max = Math.max(...historico) || 1;
  const pts = historico.map((v, i) => {
    const x = (i / (historico.length - 1)) * W;
    const y = H - ((v - min) / (max - min + 0.001)) * (H - 4) - 2;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(' ');
  const colorMap = { red: '#ef4444', yellow: '#eab308', green: '#22c55e' };
  const c = colorMap[cor] || '#64748b';
  return `<svg class="sparkline" viewBox="0 0 ${W} ${H}">
    <polyline points="${pts}" fill="none" stroke="${c}" stroke-width="1.8"
      stroke-linecap="round" stroke-linejoin="round" opacity="0.8"/>
  </svg>`;
}

// ── Renderiza os cards de sensores ──────────────────
function renderSensores(sensores) {
  const grid = document.getElementById('sensors-grid');
  grid.innerHTML = sensores.map(s => {
    const cls   = classeStatus(s);
    const [bc, bt] = badgeStatus(s);
    const cor   = corBarra(s);
    const perc  = pct(s).toFixed(1);
    return `
    <div class="sensor-card ${cls}">
      <div class="sensor-header">
        <span class="sensor-name">${s.nome}</span>
        <span class="sensor-badge ${bc}">${bt}</span>
      </div>
      <div class="sensor-value">
        ${s.nivel_atual.toFixed(1)}<span class="sensor-unit">${s.unidade}</span>
      </div>
      <div class="sensor-critico">Nível crítico: ${s.nivel_critico}${s.unidade}</div>
      <div class="bar-track">
        <div class="bar-fill ${cor}" style="width:${perc}%"></div>
      </div>
      ${sparkline(s.historico, cor)}
      <div class="sensor-footer">
        <span>Leituras: ${s.total_leituras}</span>
        <span>Alertas: ${s.total_alertas}</span>
      </div>
    </div>`;
  }).join('');
}

// ── Renderiza alertas recentes ─────────────────────
function renderAlertas(sensores) {
  const lista = document.getElementById('alertas-list');
  const criticos = sensores.filter(s => s.em_alerta);
  if (criticos.length === 0) {
    lista.innerHTML = '<div class="empty-state">✅ Nenhum alerta crítico no momento</div>';
    return;
  }
  const agora = new Date().toLocaleTimeString('pt-BR');
  lista.innerHTML = criticos.map(s => `
    <div class="alerta-item">
      <span class="alerta-icon">🚨</span>
      <span class="alerta-msg">
        <strong>${s.nome}</strong> — nível ${s.nivel_atual.toFixed(1)}${s.unidade}
        abaixo do crítico (${s.nivel_critico}${s.unidade})
      </span>
      <span class="alerta-time">${agora}</span>
    </div>`).join('');
}

// ── Atualiza estatísticas do header ────────────────
function atualizarStats(dados) {
  document.getElementById('stat-sensores').textContent = dados.sensores.length;
  document.getElementById('stat-ciclos').textContent   = dados.ciclos;
  document.getElementById('stat-erros').textContent    = dados.erros_api;
  document.getElementById('uptime').textContent        = dados.uptime ? '⏱ ' + dados.uptime : '';

  const totalAlertas = dados.sensores.reduce((acc, s) => acc + s.total_alertas, 0);
  document.getElementById('stat-alertas').textContent = totalAlertas;

  const dot = document.getElementById('dot');
  const txt = document.getElementById('status-txt');
  if (dados.rodando) {
    dot.className = 'dot';
    txt.textContent = 'IoT Ativo';
  } else {
    dot.className = 'dot off';
    txt.textContent = 'IoT Parado';
  }
}

// ── Server-Sent Events ─────────────────────────────
const evtSource = new EventSource('/api/iot/stream');
evtSource.onmessage = e => {
  const dados = JSON.parse(e.data);
  atualizarStats(dados);
  renderSensores(dados.sensores);
  renderAlertas(dados.sensores);
};
evtSource.onerror = () => {
  document.getElementById('status-txt').textContent = 'Sem conexão';
  document.getElementById('dot').className = 'dot off';
};

// ── Controles Iniciar / Parar ──────────────────────
function controlar(acao) {
  fetch('/api/iot/' + acao, { method: 'POST' })
    .then(r => r.json())
    .then(d => console.log(d.mensagem));
}
</script>
</body>
</html>'''


@iot_bp.route('/iot')
def dashboard():
    """Serve o dashboard HTML do módulo IoT."""
    return DASHBOARD_HTML
