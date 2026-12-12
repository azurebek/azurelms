/* A socket is a hint. Advance only after applying a complete authorized page. */
window.MessengerRecovery = function (root, {socket, apply, reset, revoked, blocked}) {
  let current = Number(root.dataset.eventCursor || 0), busy = false, again = false, epoch = 0;
  let lastPong = Date.now(), lastSocket = null;

  async function recover() {
    if (busy) { again = true; return; }
    if (blocked() || document.hidden || !navigator.onLine) return;
    const started = epoch;
    busy = true;
    try {
      do {
        again = false;
        const response = await fetch(root.dataset.historyUrl + '?after_event_cursor=' + current, {
          credentials: 'same-origin', cache: 'no-store', signal: AbortSignal.timeout(15000)
        });
        if (blocked() || started !== epoch) return;
        if (response.redirected || [401, 403, 404].includes(response.status)) { revoked(); return; }
        const data = await response.json();
        if (blocked() || started !== epoch) return;
        if (data.code === 'snapshot_required') { await reset(); return; }
        if (data.code === 'upgrade_required') { await reset(); return; }
        const next = data.scanned_through_event_cursor;
        if (!response.ok || !Number.isSafeInteger(next) || next < current ||
            next > data.snapshot_event_cursor || (next === current && data.has_more)) return;
        if (data.messages.length) apply(data.messages);
        current = next;
        again = again || data.has_more;
      } while (again && !document.hidden && !blocked() && epoch === started);
    } catch {
      // Keep the old cursor. The next heartbeat, foreground or online event retries.
    } finally { busy = false; }
  }

  function snapshot(value) {
    if (Number.isSafeInteger(value) && value >= 0) { current = value; epoch++; }
  }
  function beat() {
    if (blocked()) return;
    const ws = socket();
    if (ws !== lastSocket) { lastPong = Date.now(); lastSocket = ws; }
    if (ws?.readyState === WebSocket.OPEN) {
      if (Date.now() - lastPong > 90000) ws.close();
      else { try { ws.send('{"action":"ping"}'); } catch { ws.close(); } }
    }
    recover();
  }
  function hint(event) {
    if (event.event_type === 'pong') { lastPong = Date.now(); return true; }
    if (event.event_type !== 'inbox_changed') return false;
    window.dispatchEvent(new Event('messenger:inbox'));
    recover();
    return true;
  }
  const interval = setInterval(beat, 30000);
  window.addEventListener('online', recover);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) recover(); });
  window.addEventListener('pagehide', event => { if (!event.persisted) clearInterval(interval); });
  return {recover, snapshot, hint};
};
