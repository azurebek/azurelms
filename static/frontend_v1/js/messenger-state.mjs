/* Transport-independent draft/delivery rules. No fabricated receipts or retry. */
export const prefix = 'azurelms:v1:messenger:';
export function draftKey(scope, room, context = null) { return `${prefix}${scope}:${room}${context === null ? '' : ':lesson:' + context}`; }
export function parseDraft(raw) {
  try {
    const value = JSON.parse(raw);
    return {text: typeof value?.text === 'string' ? value.text : '', pending: value?.pending || null,
      edits: value?.edits && typeof value.edits === 'object' ? value.edits : {}};
  } catch { return {text: '', pending: null, edits: {}}; }
}
export function canSend({connected, loaded, blocked, pending, text, file}) {
  return !!(connected && loaded && !blocked && !pending && (text.trim() || file));
}
export function confirms(pending, event, user, room) {
  return !!(pending?.id && event.client_message_id === pending.id &&
    String(event.sender_id) === String(user) && String(event.room_id) === String(room) && event.message_id);
}
export function mergeMessages(current, incoming) {
  const map = new Map(current.map(m => [Number(m.id || m.message_id), m]));
  for (const message of incoming) {
    const id = Number(message.id || message.message_id);
    if (!Number.isSafeInteger(id) || id < 1) continue;
    const existing = map.get(id);
    if (existing && Number(existing.version || 1) > Number(message.version || 1)) continue;
    map.set(id, message);
  }
  return [...map.values()].sort((a, b) => Number(a.sequence || a.id || a.message_id) - Number(b.sequence || b.id || b.message_id));
}
export function composeShortcut(event) {
  return !!(event.key === 'Enter' && (event.ctrlKey || event.metaKey) && !event.isComposing);
}

// AI javobidagi `[matn](/yo'l)` bo'laklari. Faqat o'z saytimiz ichidagi yo'l havola bo'ladi;
// tashqi manzil, `//host` va `javascript:` oddiy matn bo'lib qoladi.
export function messageParts(text, origin) {
  const parts = [], source = String(text ?? '');
  let from = 0;
  for (const match of source.matchAll(/\[([^\[\]\n]{1,120})\]\((\/[^\s()]*)\)/g)) {
    let url;
    try { url = new URL(match[2], origin); } catch { continue; }
    if (url.origin !== origin) continue;
    if (match.index > from) parts.push({text: source.slice(from, match.index)});
    parts.push({text: match[1], href: url.pathname + url.search + url.hash});
    from = match.index + match[0].length;
  }
  if (from < source.length) parts.push({text: source.slice(from)});
  return parts;
}
