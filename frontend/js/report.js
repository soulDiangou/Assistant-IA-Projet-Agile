const REPORT_FORMATS = [
  { label: 'JSON',     value: 'json',     file: 'rapport_test.json' },
  { label: 'Markdown', value: 'markdown', file: 'rapport_test.md' },
  { label: 'Texte',    value: 'text',     file: 'rapport_test.txt' },
  { label: 'PDF',      value: 'pdf',      file: 'rapport_test.pdf' },
];

function statusIcon(status) {
  return { PASS: '✅', FAIL: '❌', BLOCKED: '🚫', NOT_TESTED: '⏭️' }[status] || '❓';
}

function renderReport(report) {
  const s = report.summary || {};
  const passRate = s.pass_rate || '0%';

  const detailRows = (report.test_details || []).map(d => `
    <div class="test-detail-row">
      <span class="status-badge status-${d.status}">${d.status}</span>
      <span class="test-detail-id">${escHtml(d.id || '')}</span>
      <span class="test-detail-title">${escHtml(d.title || '')}</span>
      <span class="test-detail-comment">${escHtml(d.comment || '')}</span>
    </div>`).join('');

  const recs = (report.recommendations || []).map(r =>
    `<li class="rec-item">${escHtml(r)}</li>`).join('');

  document.getElementById('report-content').innerHTML = `
    <div class="card report-section">
      <div class="report-section-title">📋 Contexte</div>
      <div class="report-text-block">${escHtml(report.context || '')}</div>
    </div>

    <div class="card report-section">
      <div class="report-section-title">📊 Synthèse</div>
      <div class="metrics-grid">
        <div class="metric-card">
          <div class="metric-value metric-accent">${s.total || 0}</div>
          <div class="metric-label">Total</div>
        </div>
        <div class="metric-card">
          <div class="metric-value metric-pass">${s.passed || 0}</div>
          <div class="metric-label">Passés</div>
        </div>
        <div class="metric-card">
          <div class="metric-value metric-fail">${s.failed || 0}</div>
          <div class="metric-label">Échoués</div>
        </div>
        <div class="metric-card">
          <div class="metric-value metric-warn">${s.blocked || 0}</div>
          <div class="metric-label">Bloqués</div>
        </div>
        <div class="metric-card">
          <div class="metric-value metric-gray">${s.not_tested || 0}</div>
          <div class="metric-label">Non testés</div>
        </div>
        <div class="metric-card">
          <div class="metric-value ${parseInt(passRate) >= 80 ? 'metric-pass' : parseInt(passRate) >= 50 ? 'metric-warn' : 'metric-fail'}">${passRate}</div>
          <div class="metric-label">Taux de réussite</div>
        </div>
      </div>
    </div>

    ${detailRows ? `
    <div class="card report-section">
      <div class="report-section-title">📝 Détail par cas de test</div>
      ${detailRows}
    </div>` : ''}

    <div class="card report-section">
      <div class="report-section-title">🔍 Analyse</div>
      <div class="report-text-block">${escHtml(report.analysis || '')}</div>
    </div>

    ${recs ? `
    <div class="card report-section">
      <div class="report-section-title">💡 Recommandations</div>
      <ul class="rec-list">${recs}</ul>
    </div>` : ''}
  `;
}

document.getElementById('btn-gen-report').addEventListener('click', async () => {
  const results = document.getElementById('report-input').value.trim();
  if (!results) { toast('Veuillez saisir les résultats de tests.', 'error'); return; }

  showLoading('Génération du rapport de test…');
  const btn = document.getElementById('btn-gen-report');
  btn.disabled = true;

  try {
    const res = await API.post('/api/report/generate', { results });
    const report = res.report;

    document.getElementById('report-title').textContent = report.title || 'Rapport de test';

    renderReport(report);

    buildExportButtons('report-export-btns', REPORT_FORMATS, async fmt => {
      const fmtObj = REPORT_FORMATS.find(f => f.value === fmt);
      try {
        await API.download('/api/report/export', { report, format: fmt }, fmtObj.file);
        toast(`Export ${fmt.toUpperCase()} téléchargé.`, 'success');
      } catch (e) {
        toast('Erreur export : ' + e.message, 'error');
      }
    });

    document.getElementById('report-result').style.display = '';
    toast('Rapport de test généré.', 'success');
  } catch (e) {
    toast(e.message, 'error');
  } finally {
    hideLoading();
    btn.disabled = false;
  }
});
