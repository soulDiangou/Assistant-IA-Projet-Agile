const STORY_FORMATS = [
  { label: 'JSON',      value: 'json',     file: 'user_stories.json' },
  { label: 'CSV',       value: 'csv',      file: 'user_stories.csv' },
  { label: 'Markdown',  value: 'markdown', file: 'user_stories.md' },
  { label: 'Texte',     value: 'text',     file: 'user_stories.txt' },
  { label: 'Jira',      value: 'jira',     file: 'user_stories_jira.json' },
  { label: 'Xray',      value: 'xray',     file: 'user_stories_xray.json' },
  { label: 'PDF',       value: 'pdf',      file: 'user_stories.pdf' },
];

function renderStories(stories) {
  const container = document.getElementById('stories-list');
  container.innerHTML = stories.map(s => {
    const bClass = priorityBadgeClass(s.priority);
    const ac = (s.acceptance_criteria || []).map(a => `<li>${escHtml(a)}</li>`).join('');
    return `
      <div class="story-card">
        <div class="story-card-header">
          <div>
            <div class="story-id">${escHtml(s.id)}</div>
            <div class="story-title">${escHtml(s.title)}</div>
          </div>
        </div>
        <div class="story-meta">
          <span class="badge ${bClass}">${escHtml(s.priority)}</span>
          <span class="badge badge-score">Score : ${escHtml(String(s.score))}</span>
          <span class="badge badge-points">${escHtml(String(s.story_points))} pts</span>
        </div>
        <div class="story-description">
          <em>En tant que</em> ${escHtml(s.as_a)},<br>
          <em>je veux</em> ${escHtml(s.i_want)},<br>
          <em>afin de</em> ${escHtml(s.so_that)}.
        </div>
        ${ac ? `<div class="story-ac"><div class="story-ac-title">Critères d'acceptation</div><ul>${ac}</ul></div>` : ''}
      </div>`;
  }).join('');
}

document.getElementById('btn-gen-stories').addEventListener('click', async () => {
  const need = document.getElementById('stories-need').value.trim();
  if (!need) { toast('Veuillez saisir un besoin.', 'error'); return; }

  showLoading('Génération des user stories…');
  const btn = document.getElementById('btn-gen-stories');
  btn.disabled = true;

  try {
    const res = await API.post('/api/stories/generate', { need });
    AppState.lastStories = res.stories;

    renderStories(res.stories);

    const count = res.stories.length;
    document.getElementById('stories-count').textContent =
      `${count} user stor${count > 1 ? 'ies' : 'y'} générée${count > 1 ? 's' : ''}`;

    buildExportButtons('stories-export-btns', STORY_FORMATS, async fmt => {
      const fmtObj = STORY_FORMATS.find(f => f.value === fmt);
      try {
        await API.download('/api/stories/export', { stories: AppState.lastStories, format: fmt }, fmtObj.file);
        toast(`Export ${fmt.toUpperCase()} téléchargé.`, 'success');
      } catch (e) {
        toast('Erreur export : ' + e.message, 'error');
      }
    });

    document.getElementById('stories-result').style.display = '';

    // Enable import button on test cases page
    document.getElementById('import-stories-bar').style.display = 'flex';

    toast(`${count} user stories générées avec succès.`, 'success');
  } catch (e) {
    toast(e.message, 'error');
  } finally {
    hideLoading();
    btn.disabled = false;
  }
});

// Import last story into test cases input
document.getElementById('btn-import-story').addEventListener('click', () => {
  if (!AppState.lastStories || !AppState.lastStories.length) return;
  const s = AppState.lastStories[0];
  const text = `En tant que ${s.as_a}, je veux ${s.i_want}, afin de ${s.so_that}.\n\nCritères d'acceptation :\n${(s.acceptance_criteria || []).map(a => '- ' + a).join('\n')}`;
  document.getElementById('tc-story').value = text;
  navigateTo('testcases');
  toast('User story importée dans le formulaire Cas de test.', 'info');
});
