const ROBOT_FORMATS = [
  { label: 'Fichier .robot', value: 'robot',    file: 'tests.robot' },
  { label: 'Markdown',       value: 'markdown', file: 'robot_tests.md' },
  { label: 'Texte',          value: 'text',     file: 'robot_tests.txt' },
  { label: 'PDF',            value: 'pdf',      file: 'robot_tests.pdf' },
];

document.getElementById('btn-gen-robot').addEventListener('click', async () => {
  const input = document.getElementById('robot-input').value.trim();
  if (!input) { toast('Veuillez saisir les cas de test à automatiser.', 'error'); return; }

  showLoading('Génération du script Robot Framework…');
  const btn = document.getElementById('btn-gen-robot');
  btn.disabled = true;

  try {
    const res = await API.post('/api/robot/generate', { test_cases: input });
    AppState.lastRobotScript = res.script;

    document.getElementById('robot-script').textContent = res.script;

    buildExportButtons('robot-export-btns', ROBOT_FORMATS, async fmt => {
      const fmtObj = ROBOT_FORMATS.find(f => f.value === fmt);
      try {
        await API.download('/api/robot/export', { script: AppState.lastRobotScript, format: fmt }, fmtObj.file);
        toast(`Export ${fmt.toUpperCase()} téléchargé.`, 'success');
      } catch (e) {
        toast('Erreur export : ' + e.message, 'error');
      }
    });

    document.getElementById('robot-result').style.display = '';
    toast('Script Robot Framework généré.', 'success');
  } catch (e) {
    toast(e.message, 'error');
  } finally {
    hideLoading();
    btn.disabled = false;
  }
});

document.getElementById('btn-copy-robot').addEventListener('click', async () => {
  const script = document.getElementById('robot-script').textContent;
  if (!script) return;
  try {
    await navigator.clipboard.writeText(script);
    const btn = document.getElementById('btn-copy-robot');
    btn.classList.add('copied');
    btn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 13l4 4L19 7"/></svg> Copié !`;
    setTimeout(() => {
      btn.classList.remove('copied');
      btn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"/></svg> Copier`;
    }, 2000);
  } catch (_) {
    toast('Impossible de copier dans le presse-papier.', 'error');
  }
});
