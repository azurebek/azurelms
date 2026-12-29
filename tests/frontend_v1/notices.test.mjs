import assert from 'node:assert/strict';
import test from 'node:test';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';

const code = readFileSync(new URL('../../static/frontend_v1/js/notices.js', import.meta.url), 'utf8');
function notice(kind) {
  const on = target => (type, fn) => {target[type] = fn;};
  const close = {hidden: true, on: {}}; close.addEventListener = on(close.on);
  const list = {children: [1], remove() {this.gone = true;}};
  const node = {dataset: {notice: kind}, on: {}, classList: {add() {}}, parentElement: list, close, querySelector: () => close, remove() {this.gone = true; list.children = [];}};
  node.addEventListener = on(node.on);
  return node;
}
function harness({notices, timers}) {
  runInNewContext(code, {
    document: {querySelectorAll: () => notices},
    setTimeout: (fn, ms) => timers.push({fn, ms}), clearTimeout: id => {if (id) timers[id - 1] = null;},
  });
}
test('ordinary notices leave by themselves, errors wait for the close button', () => {
  const timers = [], auto = notice('auto'), error = notice('keep');
  const run = () => {while (timers.some(Boolean)) {const i = timers.findIndex(Boolean), {fn} = timers[i]; timers[i] = null; fn();}};
  harness({notices: [auto, error], timers});
  assert.equal(auto.close.hidden, false);
  auto.on.pointerenter(); run(); assert.equal(auto.gone, undefined);
  auto.on.pointerleave(); assert.equal(timers.filter(Boolean)[0].ms, 6000);
  run(); assert.equal(auto.gone, true); assert.equal(auto.parentElement.gone, true);
  assert.equal(error.gone, undefined);
  error.close.on.click(); run(); assert.equal(error.gone, true);
});
