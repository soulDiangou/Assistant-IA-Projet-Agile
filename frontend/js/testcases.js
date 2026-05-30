const TC_FORMATS = [
  { label: 'JSON',     value: 'json',     file: 'cas_de_test.json' },
  { label: 'CSV',      value: 'csv',      file: 'cas_de_test.csv' },
  { label: 'Markdown', value: 'markdown', file: 'cas_de_test.md' },
  { label: 'Texte',    value: 'text',     file: 'cas_de_test.txt' },
  { label: 'Jira',     value: 'jira',     file: 'cas_de_test_jira.json' },
  { label: 'Xray',     value: 'xray',     file: 'cas_de_test_xray.json' },
  { label: 'PDF',      value: 'pdf',      file: 'cas_de_test.pdf' },
];

function prioClass(p) {
  if (!p) return '';
  const v = p.toLowerCase();
  if (v === 'haute') return 'badge-prio-h';
  if (v === 'moyenne') return 'badge-prio-m';
  return 'badge-prio-l';
}

function renderTestCases(cases) {
  const container = document.getElementById('tc-list');
  container.innerHTML = cases.map(c => {
    const steps = (c.steps || []).map(s => `<li>${escHtml(s)}</li>`).join('');
    return `
      <div class="tc-card" id="tc-${escHtml(c.id)}">
        <div class="tc-header" onclick="this.closest('.tc-card').classList.toggle('open')">
          <span class="tc-id">${escHtml(c.id)}</span>
          <span class="tc-title">${escHtml(c.title)}</span>
          <div class="tc-badges">
            <span class="badge badge-type">${escHtml(c.type || '')}</span>
            <span class="badge ${prioClass(c.priority)}">${escHtml(c.priority || '')}</span>
          </div>
          <svg class="tc-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 9l-7 7-7-7"/></svg>
        </div>
        <div class="tc-body">
          ${c.prerequisites ? `<div class="tc-field"><div class="tc-field-label">Prérequis</div><div class="tc-field-value">${escHtml(c.prerequisites)}</div></div>` : ''}
          ${steps ? `<div class="tc-field"><div class="tc-field-label">Étapes</div><ol class="tc-steps">${steps}</ol></div>` : ''}
          <div class="tc-field">
            <div class="tc-field-label">Résultat attendu</div>
            <div class="expected-result">${escHtml(c.expected_result || '')}</div>
          </div>
        </div>
      </div>`;
  }).join('');
}

document.getElementById('btn-gen-testcases').addEventListener('click', async () => {
  const story = document.getElementById('tc-story').value.trim();
  if (!story) { toast('Veuillez saisir ou coller une user story.', 'error'); return; }

  showLoading('Génération des cas de test…');
  const btn = document.getElementById('btn-gen-testcases');
  btn.disabled = true;

  try {
    const res = await API.post('/api/testcases/generate', { user_story: story });
    AppState.lastTestCases = res.test_cases;

    renderTestCases(res.test_cases);

    const count = res.test_cases.length;
    document.getElementById('tc-count').textContent =
      `${count} cas de test généré${count > 1 ? 's' : ''}`;

    const warningEl = document.getElementById('tc-warning');
    if (res.warning) {
      warningEl.style.display = 'flex';
      warningEl.textContent = res.warning;
    } else {
      warningEl.style.display = 'none';
    }

    buildExportButtons('tc-export-btns', TC_FORMATS, async fmt => {
      const fmtObj = TC_FORMATS.find(f => f.value === fmt);
      try {
        await API.download('/api/testcases/export', { test_cases: AppState.lastTestCases, format: fmt }, fmtObj.file);
        toast(`Export ${fmt.toUpperCase()} téléchargé.`, 'success');
      } catch (e) {
        toast('Erreur export : ' + e.message, 'error');
      }
    });

    document.getElementById('tc-result').style.display = '';

    // Enable import on Robot page
    document.getElementById('import-testcases-bar').style.display = 'flex';

    toast(`${count} cas de test générés.`, 'success');
  } catch (e) {
    toast(e.message, 'error');
  } finally {
    hideLoading();
    btn.disabled = false;
  }
});

document.getElementById('btn-import-tc').addEventListener('click', () => {
  if (!AppState.lastTestCases || !AppState.lastTestCases.length) return;
  const text = AppState.lastTestCases.map(c =>
    `${c.id} - ${c.title}\nÉtapes : ${(c.steps || []).join(' | ')}\nRésultat : ${c.expected_result}`
  ).join('\n\n');
  document.getElementById('robot-input').value = text;
  navigateTo('robot');
  toast('Cas de test importés dans le formulaire Robot Framework.', 'info');
});
