/* Both renderers acknowledge only the latest message actually on screen. */
(() => {
  const root = document.querySelector('[data-read-url]');
  const viewport = root?.querySelector('[data-history], [data-chat-messages]');
  let revision = 0, inboxTimer;
  function paint(room, count) {
    for (const badge of document.querySelectorAll('[data-unread-for="' + room + '"]')) {
      badge.textContent = String(count);
      badge.setAttribute('aria-label', count + ' ta o‘qilmagan');
      badge.hidden = !count;
      badge.style.display = count ? '' : 'none';
    }
  }
  async function refreshInbox() {
    if (document.hidden || !navigator.onLine) return;
    const ticket = ++revision;
    try {
      const res = await fetch('/messenger/inbox-snapshot/', {
        cache: 'no-store', credentials: 'same-origin', redirect: 'error', signal: AbortSignal.timeout(12000)
      });
      if (!res.ok) return;
      const data = await res.json();
      if (ticket !== revision || data.status !== 'success') return;
      const allowed = new Map(data.rooms.map(room => [String(room.id), room]));
      for (const badge of document.querySelectorAll('[data-unread-for]')) {
        const room = allowed.get(badge.dataset.unreadFor);
        const link = badge.closest('a');
        if (!room) { link?.remove(); continue; }
        paint(room.id, room.unread_count);
        const preview = link?.querySelector('.s-mw-preview,.sb-item-preview');
        if (preview && room.last_message_text) preview.textContent = room.last_message_text.slice(0, 90);
      }
    } catch { /* Keep last confirmed counts until the next sync. */ }
  }
  function requestInbox() {
    clearTimeout(inboxTimer);
    inboxTimer = setTimeout(refreshInbox, 180);
  }
  for (const event of ['messenger:inbox', 'online', 'focus', 'pageshow']) window.addEventListener(event, requestInbox);
  document.addEventListener('visibilitychange', requestInbox);
  setInterval(refreshInbox, 30000);
  if (!viewport) return;
  const rows = root.querySelector('[data-messages]') || viewport;
  let ack = '', timer, busy = false;
  function visibleTail() {
    if (document.visibilityState !== 'visible' || !document.hasFocus() || document.querySelector('dialog[open]')) return;
    const tail = rows.querySelectorAll(':scope > [data-message-id]');
    const last = tail[tail.length - 1];
    if (!last) return;
    const box = last.getBoundingClientRect(), panel = viewport.getBoundingClientRect();
    if (!box.width || !box.height || box.bottom > Math.min(panel.bottom, innerHeight) + 2 ||
        box.bottom < Math.max(panel.top, 0) + 1) return;
    const visible = document.elementFromPoint((box.left + box.right) / 2, box.bottom - 1);
    if (visible && last.contains(visible)) return last.dataset.messageId;
  }
  async function read() {
    const id = visibleTail();
    const csrf = document.querySelector('[name=csrfmiddlewaretoken]')?.value;
    if (!id || id === ack || busy || !csrf) return;
    busy = true;
    try {
      const res = await fetch(root.dataset.readUrl, {
        method: 'POST', credentials: 'same-origin', redirect: 'error',
        headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
        body: JSON.stringify({through_message_id: id}),
      });
      if (!res.ok) return;
      const data = await res.json();
      if (data.status !== 'success') return;
      ack = id;
      revision++;
      paint(data.room_id, data.unread_count);
      requestInbox();
    } catch (_) {
      // Keep the unread badge. The next visibility, scroll or network event retries.
    } finally {
      busy = false;
      if (id !== visibleTail()) schedule();
    }
  }
  function schedule() {
    clearTimeout(timer);
    timer = setTimeout(read, 220);
  }
  new MutationObserver(schedule).observe(rows, {childList: true, subtree: true, attributes: true, attributeFilter: ['data-message-id']});
  viewport.addEventListener('scroll', schedule, {passive: true});
  document.addEventListener('visibilitychange', schedule);
  for (const event of ['online', 'focus', 'resize', 'pageshow']) window.addEventListener(event, schedule);
  setInterval(schedule, 15000);
  schedule();
})();
