/* ============================================================
   Salvo — live client
   Progressive enhancement: connects to the FastAPI WebSocket
   when served over http(s). Degrades silently when the page is
   opened as a static file (file://) — the design still works.
   ============================================================ */
(function () {
  // Don't attempt a socket when opened directly from disk.
  if (location.protocol === 'file:') return;

  const onDashboard = !!document.querySelector('.stream');
  const statusEl = document.getElementById('ws-status');
  const dotEl = document.getElementById('ws-dot');

  function setStatus(text, color) {
    if (statusEl) statusEl.textContent = text;
    if (dotEl) dotEl.style.background = color;
  }

  let ws;
  try {
    const proto = location.protocol === 'https:' ? 'wss' : 'ws';
    ws = new WebSocket(`${proto}://${location.host}/ws`);
  } catch (e) {
    setStatus('WebSocket unavailable', 'var(--fg-4)');
    return;
  }

  ws.addEventListener('open',  () => setStatus('WebSocket connected', 'var(--mint)'));
  ws.addEventListener('close', () => setStatus('WebSocket disconnected', 'var(--red)'));
  ws.addEventListener('error', () => setStatus('WebSocket error', 'var(--amber)'));

  ws.addEventListener('message', (msg) => {
    let payload;
    try { payload = JSON.parse(msg.data); } catch (e) { return; }
    if (payload.type === 'activity' && onDashboard) prependEvent(payload.event);
  });

  const TAG = {
    fix:    { cls: 'fix', label: 'AUTO-FIX' },
    pr:     { cls: 'pr',  label: 'PR' },
    memory: { cls: 'mem', label: 'MEMORY' }
  };

  function prependEvent(e) {
    const stream = document.querySelector('.stream');
    if (!stream) return;
    const t = TAG[e.kind] || TAG.fix;

    const el = document.createElement('div');
    el.className = 'ev';
    el.style.opacity = '0';
    el.style.transition = 'opacity .4s ease';
    el.innerHTML =
      '<span class="etime">' + e.time + '</span>' +
      '<span class="etag ' + t.cls + '">' + t.label + '</span>' +
      '<span class="etext">' + e.text + '</span>';

    stream.prepend(el);
    requestAnimationFrame(() => { el.style.opacity = '1'; });

    // keep the stream from growing forever
    const rows = stream.querySelectorAll('.ev');
    if (rows.length > 30) rows[rows.length - 1].remove();
  }
})();
