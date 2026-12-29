// Bosh sahifa hujjati ustidagi sof amallar: DOM ham, tarmoq ham yo'q. Yakuniy tekshiruv — serverda.

export const isPinned = block => block.type === 'announcement' || block.type === 'hero';

export const specOf = (catalog, type) => catalog.blocks.find(item => item.type === type);

const withBlocks = (value, blocks) => ({...value, blocks});

export function patchBlock(value, id, patch) {
  return withBlocks(value, value.blocks.map(block => block.id === id ? {...block, ...patch} : block));
}

export function setField(value, id, key, next) {
  const block = value.blocks.find(item => item.id === id);
  return patchBlock(value, id, {fields: {...block.fields, [key]: next}});
}

export function setSeo(value, key, next) {
  return {...value, seo: {...value.seo, [key]: next}};
}

export function canMove(value, id, step) {
  const index = value.blocks.findIndex(block => block.id === id);
  const other = value.blocks[index + step];
  return index >= 0 && Boolean(other) && !isPinned(value.blocks[index]) && !isPinned(other);
}

export function move(value, id, step) {
  if (!canMove(value, id, step)) return value;
  const blocks = [...value.blocks];
  const index = blocks.findIndex(block => block.id === id);
  [blocks[index], blocks[index + step]] = [blocks[index + step], blocks[index]];
  return withBlocks(value, blocks);
}

export function addable(value, catalog) {
  return catalog.blocks.filter(spec => !spec.once || !value.blocks.some(block => block.type === spec.type));
}

export function nextId(value, type) {
  const base = type.replaceAll('_', '-');
  const used = new Set(value.blocks.map(block => block.id));
  let number = 1;
  while (used.has(`${base}-${number}`)) number += 1;
  return `${base}-${number}`;
}

// Yangi blok tanlangan blokdan keyin tushadi; e'lon doim boshida, boshqasi bosh qismdan oldinga o'tmaydi.
export function add(value, catalog, type, afterId = null) {
  const spec = specOf(catalog, type), id = nextId(value, type);
  const fields = Object.fromEntries(spec.fields.map(field => [field.key, structuredClone(field.default)]));
  const block = {id, type, visible: true, tone: 'plain', fields};
  const hero = value.blocks.findIndex(item => item.type === 'hero');
  const selected = value.blocks.findIndex(item => item.id === afterId);
  const at = type === 'announcement' ? 0 : selected < 0 ? value.blocks.length : Math.max(selected, hero) + 1;
  return {value: withBlocks(value, value.blocks.toSpliced(at, 0, block)), id};
}

export function remove(value, id) {
  return withBlocks(value, value.blocks.filter(block => block.id !== id || block.type === 'hero'));
}

export const setCell = (rows, row, column, next) =>
  rows.map((cells, index) => index === row ? cells.map((cell, position) => position === column ? next : cell) : cells);

export const same = (left, right) => JSON.stringify(left) === JSON.stringify(right);
