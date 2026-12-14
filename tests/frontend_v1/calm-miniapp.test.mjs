import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {runInNewContext} from 'node:vm';
import {gzipSync} from 'node:zlib';

const root = new URL('../../', import.meta.url);
const read = path => readFileSync(new URL(path, root), 'utf8');
const home = read('templates/frontend_v1/calm/bot/miniapp_home.html');
const base = read('templates/frontend_v1/calm/bot/miniapp_base.html');
const entry = read('templates/frontend_v1/calm/bot/miniapp_entry.html');
const css = read('static/frontend_v1/css/calm-miniapp.css');
const code = read('static/frontend_v1/js/calm-miniapp.js');
const entryCode = read('static/frontend_v1/js/calm-miniapp-entry.js');
const legacy = read('templates/bot/miniapp_base.html');
const handoff = read('templates/bot/miniapp_handoff.html');

test('Mini App uses native tabs and protected external-browser links', () => {
  assert.doesNotMatch(home, /<iframe|tgmini/);
  for (const route of ["bot:miniapp_courses", "bot:miniapp_ai", "bot:miniapp_profile"]) {
    assert.ok(home.includes(`url '${route}'`), route);
  }
  for (const route of ["exam_center", "attendance_calendar", "certificates", "settings", "subscriptions", "help_center"]) {
    assert.ok(home.includes(`url '${route}' %}" target="_blank" rel="noopener"`), route);
  }
  assert.match(legacy, /url 'notifications' %}" target="_blank" rel="noopener"/);
  assert.match(handoff, /miniapp_handoff_url }}" target="_blank" rel="noopener"/);
  assert.match(home, /data-mini-tab="home"[\s\S]*data-mini-tab="courses"[\s\S]*data-mini-tab="menu"[\s\S]*data-mini-tab="ai"/);
  assert.doesNotMatch(home, /1 240|4-o['’]rin|19:00|Noyabr oqimi|Aziz Karimov/);
});

test('Mini App base is the isolated CALM bundle and keeps Telegram entry states', () => {
  for (const asset of ['tokens.css', 'base.css', 'calm.css', 'calm-miniapp.css',
                        'theme.js', 'calm-miniapp.js']) assert.ok(base.includes(asset), asset);
  assert.match(base, /https:\/\/telegram\.org\/js\/telegram-web-app\.js/);
  assert.doesNotMatch(base, /css\/miniapp\.css|js\/miniapp\.js/);
  assert.match(entry, /data-miniapp-entry/);
  assert.match(entry, /Kirilmoqda…/);
  assert.match(entry, /data-nonce="{{ miniapp_nonce }}"/);
  assert.match(entry, /{% csrf_token %}/);
  assert.match(entry, /target="_blank" rel="noopener"/);
});

test('quiet Mini App CSS is scoped, flat, responsive and budgeted', () => {
  const clean = css.replace(/\/\*[\s\S]*?\*\//g, '').replace(/@keyframes[^}]+\{[^}]+\}\s*/g, '');
  const selectors = [...clean.matchAll(/([^{}]+)\{[^{}]*\}/g)]
    .map(match => match[1].trim()).filter(selector => !selector.startsWith('@'));
  for (const selector of selectors) {
    for (const part of selector.split(',')) assert.match(part.trim(), /^\.s-calm-miniapp\b/);
  }
  const media = [...css.matchAll(/@media\s*\(width\s*<\s*(\d+)px\)/g)].map(match => Number(match[1]));
  assert.deepEqual([...new Set(media)], [560]);
  assert.doesNotMatch(clean, /gradient\s*\(|box-shadow\s*:/i);
  assert.match(css, /grid-template-columns:\s*repeat\(4,/);
  assert.ok(gzipSync(css, {level: 9}).length <= 3000, gzipSync(css, {level: 9}).length);
  assert.ok(gzipSync(code, {level: 9}).length <= 1500, gzipSync(code, {level: 9}).length);
});

test('Telegram theme and close controls require no domain writes', () => {
  assert.match(code, /telegram.close/);
  assert.match(code, /themeChanged/);
  assert.doesNotMatch(code, /\bfetch\s*\(|localStorage|sessionStorage|XMLHttpRequest/);
  assert.doesNotMatch(entryCode, /localStorage|sessionStorage/);
});

test('The entry script sends the CSRF header and browser-bound nonce', async () => {
  let posted;
  let landed;
  const fields = {
    '[name=csrfmiddlewaretoken]': {value: 'test-csrf'},
    '[data-mini-spinner]': {}, '[data-mini-entry-title]': {}, '[data-mini-entry-message]': {},
  };
  const root = {dataset: {nonce: 'test-nonce', authUrl: '/bot/miniapp/auth/'},
    querySelector: selector => fields[selector]};
  await new Promise(resolve => {
    runInNewContext(entryCode, {
      document: {querySelector: () => root},
      window: {
        Telegram: {WebApp: {initData: 'fixture'}},
        location: {replace(path) { landed = path; resolve(); }},
      },
      fetch: async (url, options) => {
        posted = {url, options};
        return {ok: true, json: async () => ({status: 'success', redirect: '/bot/miniapp/home/'})};
      },
    });
  });
  assert.equal(landed, '/bot/miniapp/home/');
  assert.equal(posted.options.headers['X-CSRFToken'], 'test-csrf');
  assert.deepEqual(JSON.parse(posted.options.body), {init_data: 'fixture', nonce: 'test-nonce'});
});
