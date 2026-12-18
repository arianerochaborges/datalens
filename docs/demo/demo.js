const element = (id) => document.getElementById(id);
const format = (value) => value.toLocaleString('pt-BR');
const formatScore = (value) => value.toLocaleString('pt-BR', { minimumFractionDigits: 1 });
const pageSize = 10;
const categories = [
  ['all', 'Todos os registros'],
  ['missing', 'Valores ausentes'],
  ['invalid', 'Valores incompatíveis'],
  ['spaces', 'Espaços extras'],
  ['duplicates', 'Duplicatas exatas'],
];
const state = { cleaned: false, category: 'all', page: 0 };
let dataset;

function audit() {
  return state.cleaned ? dataset.cleaned : dataset.original;
}

function issueButtons() {
  const current = audit();
  const largest = Math.max(1, ...categories.slice(1).map(([key]) => current.issues[key].length));
  return categories.map(([key, label]) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'issue';
    button.dataset.category = key;
    button.setAttribute('aria-pressed', String(key === state.category));
    const name = document.createElement('span');
    name.textContent = label;
    const bar = document.createElement('span');
    bar.className = 'bar';
    bar.setAttribute('aria-hidden', 'true');
    if (key !== 'all') {
      const fill = document.createElement('span');
      fill.className = 'fill';
      fill.style.width = `${current.issues[key].length / largest * 100}%`;
      bar.append(fill);
    } else {
      bar.style.visibility = 'hidden';
    }
    const count = document.createElement('span');
    count.className = 'count';
    count.textContent = format(key === 'all' ? current.ids.length : current.issues[key].length);
    button.append(name, bar, count);
    return button;
  });
}

function renderTable() {
  const current = audit();
  const query = element('query').value.trim().toLocaleLowerCase('pt-BR');
  const candidates = state.category === 'all' ? current.ids : current.issues[state.category];
  const matches = query ? candidates.filter((id) => dataset.rows[id].some(
    (value) => value.toLocaleLowerCase('pt-BR').includes(query),
  )) : candidates;
  const finalPage = Math.max(0, Math.ceil(matches.length / pageSize) - 1);
  state.page = Math.min(state.page, finalPage);
  const start = state.page * pageSize;
  const rows = matches.slice(start, start + pageSize).map((id) => {
    const row = document.createElement('tr');
    for (const value of dataset.rows[id]) {
      const cell = row.insertCell();
      if (value.trim() === '') {
        const marker = document.createElement('mark');
        marker.textContent = 'Ausente';
        cell.append(marker);
      } else {
        cell.textContent = value;
      }
    }
    return row;
  });
  if (rows.length === 0) {
    const row = document.createElement('tr');
    const cell = row.insertCell();
    cell.colSpan = dataset.headers.length;
    cell.textContent = 'Nenhum registro encontrado.';
    rows.push(row);
  }
  element('table').replaceChildren(...rows);
  const category = categories.find(([key]) => key === state.category)[1];
  element('record-count').textContent = `${category} · ${format(matches.length)} registro(s) · ${state.cleaned ? 'Amostra limpa' : 'Amostra original'}`;
  element('page').textContent = `Página ${state.page + 1} de ${finalPage + 1}`;
  element('prev').disabled = state.page === 0;
  element('next').disabled = state.page === finalPage;
}

function renderAudit() {
  const current = audit();
  element('score').textContent = `${formatScore(current.score)} / 100`;
  element('rows').textContent = format(current.ids.length);
  element('columns').textContent = `${dataset.headers.length} colunas`;
  element('missing').textContent = format(current.totals.missing);
  element('duplicates').textContent = format(current.totals.duplicates);
  element('issues').replaceChildren(...issueButtons());
  renderTable();
}

function updatePreview(active) {
  element('comparison').hidden = !active;
  element('simulate').hidden = active || state.cleaned;
  element('undo').hidden = !state.cleaned;
}

function changeVersion(cleaned) {
  state.cleaned = cleaned;
  state.category = 'all';
  state.page = 0;
  element('query').value = '';
  updatePreview(false);
  renderAudit();
  element('activity').textContent = cleaned
    ? 'Limpeza aplicada à amostra. Você pode desfazer esta alteração.'
    : 'Amostra original restaurada.';
  element(cleaned ? 'undo' : 'simulate').focus();
}

async function start() {
  try {
    const response = await fetch('./data.json');
    if (!response.ok) throw new Error('Sample unavailable');
    dataset = await response.json();
  } catch {
    element('loading').hidden = true;
    element('load-error').hidden = false;
    return;
  }

  const heading = document.createElement('tr');
  for (const name of dataset.headers) {
    const cell = document.createElement('th');
    cell.scope = 'col';
    cell.textContent = name;
    heading.append(cell);
  }
  element('head').append(heading);
  element('compare-rows').textContent = `${format(dataset.original.ids.length)} → ${format(dataset.cleaned.ids.length)}`;
  element('compare-score').textContent = `${formatScore(dataset.original.score)} → ${formatScore(dataset.cleaned.score)}`;
  element('issues').addEventListener('click', (event) => {
    const selected = event.target.closest('button[data-category]');
    if (!selected) return;
    state.category = selected.dataset.category;
    state.page = 0;
    for (const button of element('issues').children) {
      button.setAttribute('aria-pressed', String(button === selected));
    }
    renderTable();
  });
  element('query').addEventListener('input', () => {
    state.page = 0;
    renderTable();
  });
  element('prev').addEventListener('click', () => {
    state.page--;
    renderTable();
  });
  element('next').addEventListener('click', () => {
    state.page++;
    renderTable();
  });
  element('simulate').addEventListener('click', () => {
    updatePreview(true);
    element('activity').textContent = 'Prévia. Os registros da tabela ainda estão na versão original.';
    element('apply').focus();
  });
  element('cancel').addEventListener('click', () => {
    updatePreview(false);
    element('activity').textContent = 'Simulação cancelada.';
    element('simulate').focus();
  });
  element('apply').addEventListener('click', () => changeVersion(true));
  element('undo').addEventListener('click', () => changeVersion(false));

  renderAudit();
  element('loading').hidden = true;
  element('demo').hidden = false;
}

void start();
