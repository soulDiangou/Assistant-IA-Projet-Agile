// ── Models per provider ───────────────────────────────────────
const MODELS = {
  openai: [
    { value: 'gpt-4o',       label: 'GPT-4o (recommandé)' },
    { value: 'gpt-4o-mini',  label: 'GPT-4o Mini (rapide)' },
    { value: 'gpt-4-turbo',  label: 'GPT-4 Turbo' },
    { value: 'gpt-3.5-turbo', label: 'GPT-3.5 Turbo (économique)' },
  ],
  anthropic: [
    { value: 'claude-opus-4-8',           label: 'Claude Opus 4.8 (puissant)' },
    { value: 'claude-sonnet-4-6',         label: 'Claude Sonnet 4.6 (recommandé)' },
    { value: 'claude-haiku-4-5-20251001', label: 'Claude Haiku 4.5 (rapide)' },
  ],
};

let currentProvider = 'openai';

function updateProviderUI(provider) {
  currentProvider = provider;
  // Cards
  document.querySelectorAll('.provider-card').forEach(c => {
    c.classList.toggle('active', c.dataset.provider === provider);
  });
  // Field visibility
  const isAzure  = provider === 'azure';
  const isOllama = provider === 'ollama';
  const isCloud  = !isAzure && !isOllama;
  document.getElementById('fields-cloud').style.display = isCloud  ? '' : 'none';
  document.getElementById('fields-azure').style.display = isAzure  ? '' : 'none';
  document.getElementById('fields-ollama').style.display = isOllama ? '' : 'none';
  // Model list
  if (isCloud) populateModels(provider);
}

function populateModels(provider) {
  const sel = document.getElementById('model-select');
  const models = MODELS[provider] || [];
  sel.innerHTML = models.map(m => `<option value="${m.value}">${m.label}</option>`).join('');
}

async function loadConfig() {
  try {
    const cfg = await API.get('/api/config');
    updateProviderUI(cfg.provider || 'openai');
    // Restore field values
    if (cfg.api_key) document.getElementById('api-key').value = cfg.api_key;
    if (cfg.model) {
      const sel = document.getElementById('model-select');
      if ([...sel.options].some(o => o.value === cfg.model)) sel.value = cfg.model;
    }
    document.getElementById('azure-key').value = cfg.api_key || '';
    document.getElementById('azure-endpoint').value = cfg.azure_endpoint || '';
    document.getElementById('azure-deployment').value = cfg.azure_deployment || '';
    document.getElementById('azure-version').value = cfg.azure_api_version || '2024-02-01';
    document.getElementById('ollama-url').value = cfg.ollama_url || 'http://localhost:11434';
    if (cfg.ollama_model) {
      const sel = document.getElementById('ollama-model');
      const exists = [...sel.options].some(o => o.value === cfg.ollama_model);
      if (!exists) {
        const opt = document.createElement('option');
        opt.value = cfg.ollama_model;
        opt.textContent = cfg.ollama_model;
        sel.prepend(opt);
      }
      sel.value = cfg.ollama_model;
    }
  } catch (_) {}
}

function buildPayload() {
  if (currentProvider === 'azure') {
    return {
      provider: 'azure',
      api_key: document.getElementById('azure-key').value.trim(),
      model: document.getElementById('azure-deployment').value.trim(),
      azure_endpoint: document.getElementById('azure-endpoint').value.trim(),
      azure_deployment: document.getElementById('azure-deployment').value.trim(),
      azure_api_version: document.getElementById('azure-version').value.trim(),
      ollama_url: 'http://localhost:11434',
      ollama_model: 'llama3',
    };
  }
  if (currentProvider === 'ollama') {
    return {
      provider: 'ollama',
      api_key: '',
      model: document.getElementById('ollama-model').value,
      azure_endpoint: '', azure_deployment: '', azure_api_version: '2024-02-01',
      ollama_url: document.getElementById('ollama-url').value.trim(),
      ollama_model: document.getElementById('ollama-model').value,
    };
  }
  return {
    provider: currentProvider,
    api_key: document.getElementById('api-key').value.trim(),
    model: document.getElementById('model-select').value,
    azure_endpoint: '', azure_deployment: '', azure_api_version: '2024-02-01',
    ollama_url: 'http://localhost:11434', ollama_model: 'llama3',
  };
}

// ── Events ─────────────────────────────────────────────────────
document.getElementById('provider-grid').addEventListener('click', e => {
  const card = e.target.closest('.provider-card');
  if (card) updateProviderUI(card.dataset.provider);
});

document.getElementById('btn-save-config').addEventListener('click', async () => {
  const btn = document.getElementById('btn-save-config');
  btn.disabled = true;
  try {
    await API.post('/api/config', buildPayload());
    const pName = { openai: 'OpenAI', anthropic: 'Anthropic', azure: 'Azure OpenAI', ollama: 'Ollama' };
    AppState.currentProvider = pName[currentProvider] || currentProvider;
    setStatusDot(true);
    toast('Configuration sauvegardée avec succès.', 'success');
  } catch (e) {
    toast(e.message, 'error');
  } finally {
    btn.disabled = false;
  }
});

document.getElementById('btn-test-config').addEventListener('click', async () => {
  const btn = document.getElementById('btn-test-config');
  btn.disabled = true;
  btn.textContent = 'Test en cours…';
  try {
    const res = await API.post('/api/config/test', {});
    if (res.success) {
      setStatusDot(true);
      toast(res.message, 'success');
    } else {
      setStatusDot(false);
      toast(res.message, 'error');
    }
  } catch (e) {
    setStatusDot(false);
    toast(e.message, 'error');
  } finally {
    btn.disabled = false;
    btn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 10V3L4 14h7v7l9-11h-7z"/></svg> Tester la connexion`;
  }
});

document.getElementById('btn-fetch-models').addEventListener('click', async () => {
  const btn = document.getElementById('btn-fetch-models');
  btn.disabled = true;
  btn.textContent = 'Récupération…';
  try {
    const res = await API.get('/api/config/ollama-models');
    if (res.models && res.models.length > 0) {
      const sel = document.getElementById('ollama-model');
      sel.innerHTML = res.models.map(m => `<option value="${m}">${m}</option>`).join('');
      toast(`${res.models.length} modèle(s) récupéré(s) depuis Ollama.`, 'success');
    } else {
      toast(res.error || 'Aucun modèle trouvé. Assurez-vous qu\'Ollama est lancé.', 'error');
    }
  } catch (e) {
    toast('Impossible de contacter Ollama : ' + e.message, 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Récupérer les modèles';
  }
});

// ── Init ──────────────────────────────────────────────────────
populateModels('openai');
loadConfig();
