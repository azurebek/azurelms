import test from 'node:test';
import assert from 'node:assert/strict';
import {add, addable, canMove, move, nextId, patchBlock, remove, same, setCell, setField, setSeo} from '../../static/backoffice/home-model.mjs';

const field = (key, value) => ({key, default: value});
const catalog = {blocks: [
  {type: 'announcement', once: true, fields: [field('text', '')]},
  {type: 'hero', once: true, fields: [field('title', '')]},
  {type: 'image_text', once: false, fields: [field('title', ''), field('rows', [])]},
  {type: 'team', once: true, fields: [field('title', 'Ustozlar')]},
]};
const block = (id, type) => ({id, type, visible: true, tone: 'plain', fields: {title: id}});
const page = (...blocks) => ({version: 1, seo: {title: '', description: ''}, blocks: blocks.map(([id, type]) => block(id, type))});
const ids = value => value.blocks.map(item => item.id);
const start = () => page(['hero', 'hero'], ['a', 'image_text'], ['b', 'team']);

test('blocks move among themselves but never above the pinned top', () => {
  const value = start();
  assert.deepEqual(ids(move(value, 'b', -1)), ['hero', 'b', 'a']);
  assert.equal(move(value, 'a', -1), value);
  assert.equal(move(value, 'hero', 1), value);
  assert.equal(canMove(value, 'b', 1), false);
  assert.equal(canMove(value, 'yoq', 1), false);
});

test('edits return a new document and leave the old one alone', () => {
  const value = start(), before = structuredClone(value);
  assert.equal(setField(value, 'a', 'title', 'Yangi').blocks[1].fields.title, 'Yangi');
  assert.equal(patchBlock(value, 'a', {visible: false}).blocks[1].visible, false);
  assert.equal(setSeo(value, 'title', 'Google').seo.title, 'Google');
  assert.deepEqual(setCell([['a', 'b'], ['c', 'd']], 1, 0, 'x'), [['a', 'b'], ['x', 'd']]);
  assert.deepEqual(value, before);
});

test('a new block gets a free id, its own defaults and an allowed place', () => {
  const value = start();
  const plain = add(value, catalog, 'image_text');
  assert.deepEqual(ids(plain.value), ['hero', 'a', 'b', 'image-text-1']);
  const second = add(plain.value, catalog, 'image_text', 'hero');
  assert.deepEqual(ids(second.value), ['hero', 'image-text-2', 'a', 'b', 'image-text-1']);
  assert.notEqual(second.value.blocks[1].fields.rows, plain.value.blocks[3].fields.rows);
  assert.deepEqual(ids(add(value, catalog, 'announcement', 'b').value), ['announcement-1', 'hero', 'a', 'b']);
  assert.equal(nextId(plain.value, 'image_text'), 'image-text-2');
});

test('single-use blocks disappear from the list and the hero cannot be removed', () => {
  const value = start();
  assert.deepEqual(addable(value, catalog).map(item => item.type), ['announcement', 'image_text']);
  assert.deepEqual(ids(remove(value, 'b')), ['hero', 'a']);
  assert.deepEqual(ids(remove(value, 'hero')), ['hero', 'a', 'b']);
  assert.equal(same(value, start()), true);
  assert.equal(same(value, remove(value, 'b')), false);
});
