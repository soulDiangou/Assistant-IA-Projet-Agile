// ── Global state ──────────────────────────────────────────────
const AppState = {
  lastStories: null,
  lastTestCases: null,
  lastRobotScript: null,
  currentProvider: null,
};

// ── Navigation ────────────────────────────────────────────────
function navigateTo(pageId) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  const page = document.getElementById(`page-${pageId}`);
  const nav = document.querySelector(`.nav-item[data-page="${pageId}"]`);
  if (page) page.classList.add('active');
  if (nav) nav.classList.add('active');
  document.querySelector('.main').scrollTop = 0;
}

document.querySelectorAll('.nav-item').forEach(item => {
  item.addEventListener('click', e => {
    e.preventDefault();
    navigateTo(item.dataset.page);
  });
});

// ── Loading overlay ───────────────────────────────────────────
function showLoading(text = 'Génération en cours…') {
  document.getElementById('loading-text').textContent = text;
  document.getElementById('loading-overlay').style.display = 'flex';
}
function hideLoading() {
  document.getElementById('loading-overlay').style.display = 'none';
}

// ── Toast notifications ───────────────────────────────────────
function toast(message, type = 'success', duration = 4000) {
  const icons = { success: '✓', error: '✕', info: 'ℹ' };
  const container = document.getElementById('toast-container');
  const el = document.createElement('div');
  el.className = `toast toast-${type}`;
  el.innerHTML = `<span class="toast-icon">${icons[type] || 'ℹ'}</span><span class="toast-msg">${message}</span>`;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = '0';
    el.style.transform = 'translateX(100%)';
    el.style.transition = '.3s ease';
    setTimeout(() => el.remove(), 300);
  }, duration);
}

// ── Provider status dot ───────────────────────────────────────
function setStatusDot(ok) {
  const dot = document.getElementById('status-dot');
  const label = document.getElementById('status-label');
  if (ok === true) {
    dot.className = 'status-dot ok';
    label.textContent = AppState.currentProvider || 'Connecté';
  } else if (ok === false) {
    dot.className = 'status-dot error';
    label.textContent = 'Erreur connexion';
  } else {
    dot.className = 'status-dot';
    label.textContent = 'Non configuré';
  }
}

// ── Export button builder ─────────────────────────────────────
function buildExportButtons(containerId, formats, onExport) {
  const container = document.getElementById(containerId);
  container.innerHTML = '';
  formats.forEach(fmt => {
    const btn = document.createElement('button');
    btn.className = 'export-btn';
    btn.textContent = fmt.label;
    btn.addEventListener('click', () => onExport(fmt.value));
    container.appendChild(btn);
  });
}

// ── Utility: MoSCoW badge class ───────────────────────────────
function priorityBadgeClass(p) {
  if (!p) return 'badge-wont';
  const v = p.toLowerCase();
  if (v.includes('must')) return 'badge-must';
  if (v.includes('should')) return 'badge-should';
  if (v.includes('could')) return 'badge-could';
  return 'badge-wont';
}

// ── Utility: escape HTML ──────────────────────────────────────
function escHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// ── Init: load config on startup ──────────────────────────────
window.addEventListener('DOMContentLoaded', async () => {
  try {
    const cfg = await API.get('/api/config');
    if (cfg.provider) {
      const pName = { openai: 'OpenAI', anthropic: 'Anthropic', azure: 'Azure OpenAI', ollama: 'Ollama' };
      AppState.currentProvider = pName[cfg.provider] || cfg.provider;
      if (cfg.api_key || cfg.provider === 'ollama') {
        setStatusDot(true);
      }
    }
  } catch (_) {}
});
