let services = [];
let currentSort = { key: 'risk', dir: 'asc' };
const TODAY = new Date();

async function loadServices() {
  const res = await fetch('/api/services');
  services = await res.json();
  init();
}

function init() {
  populateFilters();
  renderDashboard();
  renderTable();
  renderTimeline();
  renderAlerts();
  applyRoute();
}

function populateFilters() {
  const cats = [...new Set(services.map(s => s.category))].sort();
  ['filterCategory', 'timelineCategory'].forEach(id => {
    const sel = document.getElementById(id);
    if (!sel) return;
    const existing = sel.querySelectorAll('option:not(:first-child)');
    existing.forEach(o => o.remove());
    cats.forEach(c => {
      const o = document.createElement('option');
      o.value = c;
      o.textContent = c;
      sel.appendChild(o);
    });
  });
}

// ── Dashboard ──

function renderDashboard() {
  const total = services.length;
  const ga = services.filter(s => s.status === 'GA').length;
  const preview = services.filter(s => s.status === 'Preview').length;
  const deprecated = services.filter(s => s.status === 'Deprecated').length;
  const eol = services.filter(s => s.status === 'End of Life').length;
  const critical = services.filter(s => s.risk === 'Critical').length;

  document.getElementById('statsGrid').innerHTML = `
    <a class="stat-card total" href="#catalog/all"><div class="stat-label">Total Services Tracked</div><div class="stat-value">${total}</div><div class="stat-sub">Across ${new Set(services.map(s => s.category)).size} categories</div></a>
    <a class="stat-card ga" href="#catalog/ga"><div class="stat-label">Generally Available</div><div class="stat-value">${ga}</div><div class="stat-sub">Active and supported</div></a>
    <a class="stat-card preview" href="#catalog/preview"><div class="stat-label">In Preview</div><div class="stat-value">${preview}</div><div class="stat-sub">Not yet GA</div></a>
    <a class="stat-card deprecated" href="#catalog/deprecated"><div class="stat-label">Deprecated</div><div class="stat-value">${deprecated}</div><div class="stat-sub">Migration recommended</div></a>
    <a class="stat-card eol" href="#catalog/eol"><div class="stat-label">End of Life</div><div class="stat-value">${eol}</div><div class="stat-sub">No longer supported</div></a>
    <a class="stat-card critical" href="#catalog/critical"><div class="stat-label">Critical Risk</div><div class="stat-value">${critical}</div><div class="stat-sub">Immediate action required</div></a>
  `;
  document.getElementById('alertBadge').textContent = critical;

  // Category breakdown
  const catCounts = {};
  services.forEach(s => { catCounts[s.category] = (catCounts[s.category] || 0) + 1; });
  const catHtml = Object.entries(catCounts).sort((a, b) => b[1] - a[1]).map(([cat, count]) => {
    const pct = (count / total * 100).toFixed(0);
    return `<div style="display:flex;align-items:center;gap:10px;margin-bottom:8px">
      <span style="width:100px;font-size:0.82rem;font-weight:500">${cat}</span>
      <div style="flex:1;height:8px;background:var(--surface-3);border-radius:4px;overflow:hidden">
        <div style="width:${pct}%;height:100%;background:var(--azure-blue);border-radius:4px;transition:width 0.5s"></div>
      </div>
      <span style="font-size:0.78rem;color:var(--text-muted);width:24px;text-align:right">${count}</span>
    </div>`;
  }).join('');
  document.getElementById('categoryBreakdown').innerHTML = catHtml;

  // Risk breakdown
  const riskCounts = { Critical: 0, High: 0, Medium: 0, Low: 0 };
  services.forEach(s => riskCounts[s.risk]++);
  const riskColors = { Critical: 'var(--risk-critical)', High: 'var(--risk-high)', Medium: 'var(--risk-medium)', Low: 'var(--risk-low)' };
  const riskHtml = Object.entries(riskCounts).map(([risk, count]) => {
    const pct = (count / total * 100).toFixed(0);
    return `<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
      <span style="width:70px;font-size:0.82rem;font-weight:600;color:${riskColors[risk]}">${risk}</span>
      <div style="flex:1;height:8px;background:var(--surface-3);border-radius:4px;overflow:hidden">
        <div style="width:${pct}%;height:100%;background:${riskColors[risk]};border-radius:4px"></div>
      </div>
      <span style="font-size:0.85rem;font-weight:600;color:${riskColors[risk]}">${count}</span>
    </div>`;
  }).join('');
  document.getElementById('riskBreakdown').innerHTML = riskHtml;

  // Dashboard alerts (top 5)
  const alerts = getAlerts().slice(0, 5);
  document.getElementById('alertsList').innerHTML = alerts.map(a => alertItemHtml(a)).join('') ||
    '<div style="padding:20px;text-align:center;color:var(--text-muted)">No critical alerts</div>';
}

function getAlerts() {
  return services
    .filter(s => s.status === 'End of Life' || s.status === 'Deprecated')
    .sort((a, b) => (a.daysUntilEol ?? 9999) - (b.daysUntilEol ?? 9999))
    .map(s => {
      let level = 'info', title = '', desc = '';
      if (s.status === 'End of Life') {
        level = 'critical';
        title = `${s.name} has reached End of Life`;
        desc = s.replacement ? `Migrate to ${s.replacement}` : 'Evaluate alternatives';
      } else if (s.daysUntilEol !== null && s.daysUntilEol < 365) {
        level = 'warning';
        title = `${s.name} EOL in ${s.daysUntilEol} days`;
        desc = s.replacement ? `Plan migration to ${s.replacement}` : 'Begin migration planning';
      } else {
        level = 'info';
        title = `${s.name} is deprecated`;
        desc = s.replacement ? `Recommended: ${s.replacement}` : 'Review migration options';
      }
      return { level, title, desc, time: s.eolDate || 'N/A', service: s };
    });
}

function alertItemHtml(a) {
  const icon = a.level === 'critical' ? '⚠' : a.level === 'warning' ? '⏰' : 'ℹ';
  const esc = JSON.stringify(a.service.name).replace(/'/g, "&#39;");
  return `<div class="alert-item" onclick='openModal(${esc})'>
    <div class="alert-icon ${a.level}">${icon}</div>
    <div><div class="alert-title">${a.title}</div><div class="alert-desc">${a.desc}</div></div>
    <div class="alert-time">${a.time}</div>
  </div>`;
}

function renderAlerts() {
  const alerts = getAlerts();
  document.getElementById('allAlertsList').innerHTML = alerts.map(a => alertItemHtml(a)).join('') ||
    '<div style="padding:20px;text-align:center;color:var(--text-muted)">No alerts</div>';
}

// ── Table ──

function getFilteredServices() {
  const q = document.getElementById('searchInput')?.value?.toLowerCase() || '';
  const cat = document.getElementById('filterCategory')?.value || '';
  const status = document.getElementById('filterStatus')?.value || '';
  const risk = document.getElementById('filterRisk')?.value || '';
  return services.filter(s =>
    (!q || s.name.toLowerCase().includes(q) || s.category.toLowerCase().includes(q)) &&
    (!cat || s.category === cat) &&
    (!status || s.status === status) &&
    (!risk || s.risk === risk)
  );
}

function sortTable(key) {
  if (currentSort.key === key) currentSort.dir = currentSort.dir === 'asc' ? 'desc' : 'asc';
  else { currentSort.key = key; currentSort.dir = 'asc'; }
  renderTable();
}

function renderTable() {
  let data = getFilteredServices();
  const { key, dir } = currentSort;
  data.sort((a, b) => {
    let va, vb;
    if (key === 'name') { va = a.name; vb = b.name; }
    else if (key === 'category') { va = a.category; vb = b.category; }
    else if (key === 'status') { va = ['Preview', 'GA', 'Deprecated', 'End of Life'].indexOf(a.status); vb = ['Preview', 'GA', 'Deprecated', 'End of Life'].indexOf(b.status); }
    else if (key === 'gaDate') { va = a.gaDate || ''; vb = b.gaDate || ''; }
    else if (key === 'eolDate') { va = a.eolDate || 'z'; vb = b.eolDate || 'z'; }
    else if (key === 'daysUntilEol') { va = a.daysUntilEol ?? 99999; vb = b.daysUntilEol ?? 99999; }
    else if (key === 'risk') { va = a.riskOrder; vb = b.riskOrder; }
    if (va < vb) return dir === 'asc' ? -1 : 1;
    if (va > vb) return dir === 'asc' ? 1 : -1;
    return 0;
  });

  const tbody = document.getElementById('tableBody');
  if (!data.length) {
    tbody.innerHTML = `<tr><td colspan="8"><div class="no-results"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg><p>No services match your filters</p></div></td></tr>`;
  } else {
    tbody.innerHTML = data.map(s => {
      const statusClass = s.status.toLowerCase().replace(/ /g, '-').replace('generally-available', 'ga').replace('end-of-life', 'eol');
      const daysClass = s.daysUntilEol !== null ? (s.daysUntilEol < 0 ? 'urgent' : s.daysUntilEol < 365 ? 'warning' : 'ok') : 'ok';
      const daysText = s.daysUntilEol !== null ? (s.daysUntilEol < 0 ? `${Math.abs(s.daysUntilEol)}d past` : `${s.daysUntilEol}d`) : '—';
      const esc = s.name.replace(/'/g, "\\'");
      const statusOpts = ['Preview', 'GA', 'Deprecated', 'End of Life'].map(st => `<option value="${st}"${s.status === st ? ' selected' : ''}>${st}</option>`).join('');
      return `<tr onclick="openModal('${esc}')">
        <td class="service-name">${s.name}</td>
        <td class="desc-cell">${s.desc || ''}</td>
        <td><span class="category-badge">${s.category}</span></td>
        <td><select class="status-dropdown ${statusClass}" onchange="changeStatus('${esc}',this.value);event.stopPropagation()" onclick="event.stopPropagation()">${statusOpts}</select></td>
        <td>${s.gaDate || '—'}</td>
        <td>${s.eolDate || '—'}</td>
        <td><span class="days-eol ${daysClass}">${daysText}</span></td>
        <td><span class="risk-indicator risk-${s.risk.toLowerCase()}"><span class="risk-dot"></span>${s.risk}</span></td>
      </tr>`;
    }).join('');
  }
  document.getElementById('tableCount').textContent = `${data.length} service${data.length !== 1 ? 's' : ''}`;
}

function changeStatus(name, newStatus) {
  const s = services.find(x => x.name === name);
  if (!s) return;
  s.status = newStatus;
  if (newStatus === 'GA' || newStatus === 'Preview') {
    s.deprecatedDate = null; s.eolDate = null; s.daysUntilEol = null;
  }
  if (newStatus === 'End of Life' && !s.eolDate) {
    s.eolDate = TODAY.toISOString().slice(0, 10);
  }
  if (s.eolDate) {
    s.daysUntilEol = Math.ceil((new Date(s.eolDate) - TODAY) / 86400000);
  } else {
    s.daysUntilEol = null;
  }
  if (newStatus === 'End of Life') s.risk = 'Critical';
  else if (newStatus === 'Deprecated' && s.daysUntilEol !== null && s.daysUntilEol < 365) s.risk = 'Critical';
  else if (newStatus === 'Deprecated') s.risk = 'High';
  else if (newStatus === 'GA' && s.replacement) s.risk = 'Medium';
  else s.risk = 'Low';
  s.riskOrder = { Critical: 0, High: 1, Medium: 2, Low: 3 }[s.risk];
  renderTable();
  renderDashboard();
  renderAlerts();
}

function filterTable() { renderTable(); }

function clearFilters() {
  document.getElementById('searchInput').value = '';
  document.getElementById('filterCategory').value = '';
  document.getElementById('filterStatus').value = '';
  document.getElementById('filterRisk').value = '';
  renderTable();
}

// ── Timeline ──

function renderTimeline() {
  const search = document.getElementById('timelineSearch')?.value?.toLowerCase() || '';
  const cat = document.getElementById('timelineCategory')?.value || '';
  const data = services.filter(s =>
    (!search || s.name.toLowerCase().includes(search)) &&
    (!cat || s.category === cat)
  ).sort((a, b) => (a.eolDate || 'z').localeCompare(b.eolDate || 'z'));

  const startYear = 2014, endYear = 2030;
  const years = [];
  for (let y = startYear; y <= endYear; y++) years.push(y);
  const totalMonths = (endYear - startYear + 1) * 12;
  const nowOffset = ((TODAY.getFullYear() - startYear) * 12 + TODAY.getMonth()) / totalMonths * 100;

  const yearHeaders = years.map(y =>
    `<div class="timeline-year${y === TODAY.getFullYear() ? ' current' : ''}">${y}</div>`
  ).join('');

  const rows = data.map(s => {
    let bars = '';
    const makeBar = (start, end, cls) => {
      if (!start || !end) return '';
      const sd = new Date(start), ed = new Date(end);
      const sm = (sd.getFullYear() - startYear) * 12 + sd.getMonth();
      const em = (ed.getFullYear() - startYear) * 12 + ed.getMonth();
      const left = Math.max(0, sm / totalMonths * 100);
      const width = Math.max(0.5, (em - sm) / totalMonths * 100);
      return `<div class="timeline-bar ${cls}" style="left:${left}%;width:${width}%" title="${cls}: ${start} → ${end}"></div>`;
    };
    if (s.previewDate && s.gaDate) bars += makeBar(s.previewDate, s.gaDate, 'preview');
    if (s.gaDate) {
      const gaEnd = s.deprecatedDate || s.eolDate || '2030-12-31';
      bars += makeBar(s.gaDate, gaEnd, 'ga');
    }
    if (s.deprecatedDate && s.eolDate) bars += makeBar(s.deprecatedDate, s.eolDate, 'deprecated');
    if (s.eolDate) {
      const eolEnd = new Date(s.eolDate);
      eolEnd.setMonth(eolEnd.getMonth() + 3);
      bars += makeBar(s.eolDate, eolEnd.toISOString().slice(0, 10), 'eol');
    }
    const statusClass = s.status.toLowerCase().replace(/ /g, '-').replace('generally-available', 'ga').replace('end-of-life', 'eol');
    return `<div class="timeline-row" onclick="openModal('${s.name.replace(/'/g, "\\'")}')">
      <div class="timeline-label"><span class="status-badge ${statusClass}" style="font-size:0.65rem;padding:1px 6px">${s.status.charAt(0)}</span>${s.name}</div>
      <div class="timeline-bars">${bars}<div class="timeline-now" style="left:${nowOffset}%"></div></div>
    </div>`;
  }).join('');

  document.getElementById('timelineContainer').innerHTML = `
    <div class="timeline-header-bar">
      <h3>Service Lifecycle Timeline</h3>
      <div style="display:flex;gap:12px;font-size:0.75rem">
        <span style="display:flex;align-items:center;gap:4px"><span style="width:12px;height:4px;background:var(--status-preview);border-radius:2px;display:inline-block"></span>Preview</span>
        <span style="display:flex;align-items:center;gap:4px"><span style="width:12px;height:4px;background:var(--azure-blue);border-radius:2px;display:inline-block"></span>GA</span>
        <span style="display:flex;align-items:center;gap:4px"><span style="width:12px;height:4px;background:var(--status-deprecated);border-radius:2px;display:inline-block"></span>Deprecated</span>
        <span style="display:flex;align-items:center;gap:4px"><span style="width:12px;height:4px;background:var(--status-eol);border-radius:2px;display:inline-block"></span>EOL</span>
      </div>
    </div>
    <div class="timeline-scroll"><div class="timeline-grid">
      <div class="timeline-years">${yearHeaders}</div>
      ${rows}
    </div></div>`;
}

// ── Modal ──

function openModal(name) {
  const s = services.find(x => x.name === name);
  if (!s) return;
  document.getElementById('modalTitle').textContent = s.name;
  const statusClass = s.status.toLowerCase().replace(/ /g, '-').replace('generally-available', 'ga').replace('end-of-life', 'eol');
  document.getElementById('modalSubtitle').innerHTML =
    `<span class="status-badge ${statusClass}">${s.status}</span> <span class="category-badge" style="margin-left:6px">${s.category}</span>`;

  let body = `<div class="detail-grid">
    <div class="detail-item"><div class="detail-label">Preview Date</div><div class="detail-value">${s.previewDate || '—'}</div></div>
    <div class="detail-item"><div class="detail-label">GA Date</div><div class="detail-value">${s.gaDate || '—'}</div></div>
    <div class="detail-item"><div class="detail-label">Deprecated Date</div><div class="detail-value">${s.deprecatedDate || '—'}</div></div>
    <div class="detail-item"><div class="detail-label">End of Support</div><div class="detail-value">${s.eolDate || '—'}</div></div>
    <div class="detail-item"><div class="detail-label">Days Until EOL</div><div class="detail-value"><span class="days-eol ${s.daysUntilEol !== null ? (s.daysUntilEol < 0 ? 'urgent' : s.daysUntilEol < 365 ? 'warning' : 'ok') : 'ok'}">${s.daysUntilEol !== null ? (s.daysUntilEol < 0 ? Math.abs(s.daysUntilEol) + ' days past EOL' : s.daysUntilEol + ' days') : 'N/A'}</span></div></div>
    <div class="detail-item"><div class="detail-label">Risk Level</div><div class="detail-value"><span class="risk-indicator risk-${s.risk.toLowerCase()}"><span class="risk-dot"></span>${s.risk}</span></div></div>
  </div>`;

  // Lifecycle bar
  const phases = [];
  if (s.previewDate) phases.push('preview-seg');
  if (s.gaDate) phases.push('ga-seg');
  if (s.deprecatedDate) phases.push('dep-seg');
  if (s.eolDate) phases.push('eol-seg');
  if (phases.length > 1) {
    body += `<div style="margin-bottom:16px"><div class="detail-label">Lifecycle Progress</div><div class="lifecycle-bar-visual">${phases.map(p => `<div class="${p}"></div>`).join('')}</div></div>`;
  }

  if (s.replacement) {
    body += `<div class="migration-section"><h4>Recommended Replacement</h4><div class="migration-card"><div class="rec-title">${s.replacement}</div><div class="rec-desc">${s.migrationNotes || ''}</div></div></div>`;
  } else if (s.migrationNotes) {
    body += `<div class="migration-section"><h4>Notes</h4><div class="migration-card"><div class="rec-desc">${s.migrationNotes}</div></div></div>`;
  }
  if (s.migrationSteps && s.migrationSteps.length) {
    body += `<div class="migration-section"><h4>Migration Steps</h4><ol style="padding-left:18px;font-size:0.85rem;line-height:1.8;color:var(--text-secondary)">`;
    s.migrationSteps.forEach(step => { body += `<li>${step}</li>`; });
    body += `</ol></div>`;
  }
  const sourceLink = s.sourceUrl ? ` <a href="${s.sourceUrl}" target="_blank" rel="noopener" style="color:inherit">Source</a>` : '';
  body += `<p style="margin-top:16px;font-size:0.8rem;color:var(--text-secondary)">${s.checkedOn ? `Support status checked ${s.checkedOn}.${sourceLink}` : 'Support status not yet checked against Microsoft.'}</p>`;

  document.getElementById('modalBody').innerHTML = body;
  document.getElementById('modalOverlay').classList.add('active');
}

function closeModal() {
  document.getElementById('modalOverlay').classList.remove('active');
}

// ── Navigation ──

// The address after # says what is shown: "#alerts", or "#catalog/eol" for a filtered catalog.
// That lets the dashboard cards be real links, and makes Back and bookmarks work.

const CATALOG_FILTERS = {
  all: {},
  ga: { status: 'GA' },
  preview: { status: 'Preview' },
  deprecated: { status: 'Deprecated' },
  eol: { status: 'End of Life' },
  critical: { risk: 'Critical' },
};

function goTo(route) {
  if (location.hash === '#' + route) applyRoute();
  else location.hash = route;
}

function applyRoute() {
  const [view, filterName] = location.hash.slice(1).split('/');
  showView(document.getElementById('view-' + view) ? view : 'dashboard');
  if (view === 'catalog' && Object.hasOwn(CATALOG_FILTERS, filterName ?? '')) {
    const filter = CATALOG_FILTERS[filterName];
    document.getElementById('searchInput').value = '';
    document.getElementById('filterCategory').value = '';
    document.getElementById('filterStatus').value = filter.status || '';
    document.getElementById('filterRisk').value = filter.risk || '';
    renderTable();
  }
}

function showView(view) {
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.getElementById('view-' + view).classList.add('active');
  document.querySelectorAll('.nav-item[data-view]').forEach(n => n.classList.remove('active'));
  document.querySelector(`.nav-item[data-view="${view}"]`)?.classList.add('active');
}

function switchView(view) { goTo(view); }

function quickFilter(type) { goTo('catalog/' + type); }

window.addEventListener('hashchange', applyRoute);

// ── Theme ──

function toggleTheme() {
  const html = document.documentElement;
  const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  html.setAttribute('data-theme', next);
  localStorage.setItem('alm-theme', next);
}

(function () {
  const saved = localStorage.getItem('alm-theme');
  if (saved) document.documentElement.setAttribute('data-theme', saved);
})();

// ── Export ──

function exportCSV() {
  window.location.href = '/api/export';
}

// ── Keyboard ──

document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

// ── Boot ──

loadServices();
