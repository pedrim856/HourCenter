/* HourCenter — client-side logic (Django version) */

// ===== PARTICLES =====
function createParticles() {
  const container = document.getElementById('particles');
  if (!container) return;
  for (let i = 0; i < 20; i++) {
    const p = document.createElement('div');
    p.className = 'particle';
    p.style.left = Math.random() * 100 + '%';
    p.style.animationDuration = (Math.random() * 20 + 15) + 's';
    p.style.animationDelay = (Math.random() * 20) + 's';
    p.style.width = p.style.height = (Math.random() * 3 + 1) + 'px';
    container.appendChild(p);
  }
}

// ===== TOAST =====
function showToast(type, title, desc) {
  const container = document.getElementById('toast-container');
  if (!container) return;
  const icons = { success: '✅', error: '❌', info: 'ℹ️' };
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `
    <div class="toast-icon">${icons[type] || 'ℹ️'}</div>
    <div class="toast-text">
      <div class="toast-title">${title}</div>
      ${desc ? `<div class="toast-desc">${desc}</div>` : ''}
    </div>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 5000);
}

function showAchievementToast(emoji, name) {
  const container = document.getElementById('toast-container');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = 'toast achievement';
  toast.innerHTML = `
    <div class="toast-icon">${emoji}</div>
    <div class="toast-text">
      <div class="toast-title">Conquista desbloqueada!</div>
      <div class="toast-desc">${name}</div>
    </div>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 6000);
  fireConfetti();
}

// ===== DJANGO MESSAGES → TOASTS =====
function processDjangoMessages() {
  const msgs = window.djangoMessages || [];
  msgs.forEach((m, i) => {
    setTimeout(() => {
      try {
        const data = JSON.parse(m.msg);
        if (data.type === 'achievement') {
          showAchievementToast(data.emoji, data.name);
        } else {
          showToast('success', m.msg);
        }
      } catch {
        if (m.tags && m.tags.includes('error')) {
          showToast('error', m.msg);
        } else {
          showToast('success', m.msg);
        }
      }
    }, i * 700);
  });
}

// ===== RING ANIMATION (dashboard) =====
function animateRing() {
  const data = window.dashboardData;
  if (!data) return;
  const r = 74, circ = 2 * Math.PI * r; // r matches SVG (180x180 viewBox, r=74)
  const circle = document.getElementById('ring-circle');
  const bar = document.getElementById('ring-bar');
  const pctText = document.getElementById('ring-pct-text');
  const hoursText = document.getElementById('ring-hours-text');
  if (!circle) return;
  setTimeout(() => {
    circle.style.strokeDashoffset = circ - (data.pct / 100) * circ;
    if (bar) bar.style.width = data.pct + '%';
    if (pctText) pctText.textContent = data.pct.toFixed(1) + '%';
    if (hoursText) hoursText.textContent = data.total.toFixed(1);
  }, 100);
}

// ===== CONFETTI =====
function fireConfetti(duration = 2500) {
  const canvas = document.getElementById('confetti-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  const isGold = document.body.classList.contains('mode-conquista');
  const colors = isGold
    ? ['#d4af37', '#ffd700', '#ffe66d', '#fff4b2', '#fff8e1']
    : ['#7c3aed', '#a855f7', '#c084fc', '#e9d5ff', '#6366f1', '#ec4899'];
  const pieces = [];
  for (let i = 0; i < 120; i++) {
    pieces.push({
      x: Math.random() * canvas.width, y: -20,
      w: Math.random() * 10 + 4, h: Math.random() * 6 + 3,
      color: colors[Math.floor(Math.random() * colors.length)],
      vx: (Math.random() - 0.5) * 4, vy: Math.random() * 3 + 2,
      rot: Math.random() * 360, vrot: (Math.random() - 0.5) * 8,
      opacity: 1,
    });
  }
  const start = Date.now();
  function frame() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const elapsed = Date.now() - start;
    pieces.forEach(p => {
      p.x += p.vx; p.y += p.vy; p.rot += p.vrot; p.vy += 0.05;
      if (duration - elapsed < 500) p.opacity = Math.max(0, p.opacity - 0.02);
      ctx.save();
      ctx.globalAlpha = p.opacity;
      ctx.translate(p.x, p.y);
      ctx.rotate((p.rot * Math.PI) / 180);
      ctx.fillStyle = p.color;
      ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
      ctx.restore();
    });
    if (elapsed < duration + 1000) requestAnimationFrame(frame);
    else ctx.clearRect(0, 0, canvas.width, canvas.height);
  }
  frame();
}

// ===== CONQUEST OVERLAY =====
function closeConquestOverlay() {
  const overlay = document.getElementById('conquest-overlay');
  if (overlay) overlay.classList.remove('open');
  // Reload to apply new gold theme from server
  window.location.reload();
}

// ===== ACTIVITY FORM =====
function onCategoryChange(catId) {
  const cats = window.categoriesData || [];
  const cat = cats.find(c => c.id === catId);

  const descEl = document.getElementById('cat-desc');
  if (descEl) descEl.textContent = cat ? cat.desc : '';

  const olimpWrap = document.getElementById('olimpiadas-wrap');
  const hoursGroup = document.getElementById('hours-group');
  const hoursInput = document.getElementById('id_hours');

  if (catId === 'olimpiadas') {
    if (olimpWrap) olimpWrap.style.display = '';
    if (hoursGroup) hoursGroup.style.display = 'none';
    if (hoursInput) { hoursInput.value = ''; hoursInput.required = false; }
  } else {
    if (olimpWrap) olimpWrap.style.display = 'none';
    if (hoursGroup) hoursGroup.style.display = '';
    if (hoursInput) hoursInput.required = true;
  }
  checkLimitWarn();
}

function updateOlympicHours() {
  const phases = parseInt(document.getElementById('id_phases')?.value) || 0;
  const hours = phases * 6;
  const hoursInput = document.getElementById('id_hours');
  if (hoursInput) hoursInput.value = hours || '';
  const preview = document.getElementById('olympic-preview');
  if (preview) preview.textContent = phases > 0 ? `= ${hours}h (${phases} fase${phases > 1 ? 's' : ''} × 6h)` : '';
}

function checkLimitWarn() {
  const catId = document.getElementById('id_category')?.value;
  const year = document.getElementById('id_year')?.value;
  const hours = parseFloat(document.getElementById('id_hours')?.value) || 0;
  const cats = window.categoriesData || [];
  const cat = cats.find(c => c.id === catId);

  const warn = document.getElementById('limit-warn');
  const exceeded = document.getElementById('limit-exceeded');

  if (!cat || !cat.limit_per_year) {
    warn?.classList.remove('show');
    exceeded?.classList.remove('show');
    return;
  }

  const key = `${catId}-${year}`;
  const currentH = (window.categoryYearHours || {})[key] || 0;
  const newTotal = currentH + hours;

  if (newTotal > cat.limit_per_year) {
    warn?.classList.remove('show');
    exceeded?.classList.add('show');
  } else if (newTotal > cat.limit_per_year * 0.8) {
    warn?.classList.add('show');
    exceeded?.classList.remove('show');
  } else {
    warn?.classList.remove('show');
    exceeded?.classList.remove('show');
  }
}

// ===== FILE DROP =====
function setupFileDrop() {
  const drop = document.getElementById('file-drop');
  if (!drop) return;
  drop.addEventListener('dragover', e => { e.preventDefault(); drop.classList.add('dragover'); });
  drop.addEventListener('dragleave', () => drop.classList.remove('dragover'));
  drop.addEventListener('drop', e => {
    e.preventDefault();
    drop.classList.remove('dragover');
    const input = document.getElementById('id_files');
    if (input && e.dataTransfer.files.length) {
      const dt = new DataTransfer();
      Array.from(e.dataTransfer.files).forEach(f => dt.items.add(f));
      input.files = dt.files;
      updateFileDisplay(input.files);
    }
  });
}

function updateFileDisplay(files) {
  const list = document.getElementById('file-list-preview');
  if (!list) return;
  list.innerHTML = '';
  Array.from(files).forEach(f => {
    const item = document.createElement('div');
    item.className = 'file-list-item';
    const kb = (f.size / 1024).toFixed(1);
    item.innerHTML = `<span>📎</span><span class="file-list-name">${f.name}</span><span class="file-list-size">${kb} KB</span>`;
    list.appendChild(item);
  });
}

// ===== INIT =====
document.addEventListener('DOMContentLoaded', () => {
  createParticles();
  animateRing();
  processDjangoMessages();
  setupFileDrop();

  // Trigger conquest confetti if overlay is present
  if (document.getElementById('conquest-overlay')?.classList.contains('open')) {
    fireConfetti(5000);
  }

  // Activity form: init category state if editing
  const catSelect = document.getElementById('id_category');
  if (catSelect && catSelect.value) {
    onCategoryChange(catSelect.value);
  }

  const phasesInput = document.getElementById('id_phases');
  if (phasesInput) phasesInput.addEventListener('input', updateOlympicHours);

  const hoursInput = document.getElementById('id_hours');
  if (hoursInput) hoursInput.addEventListener('input', checkLimitWarn);

  const yearInput = document.getElementById('id_year');
  if (yearInput) yearInput.addEventListener('change', checkLimitWarn);

  const fileInput = document.getElementById('id_files');
  if (fileInput) fileInput.addEventListener('change', () => updateFileDisplay(fileInput.files));
});
