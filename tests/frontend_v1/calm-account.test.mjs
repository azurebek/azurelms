import assert from 'node:assert/strict';
import test from 'node:test';
import {readFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';

const read = path => readFileSync(new URL(`../../templates/frontend_v1/calm/${path}`, import.meta.url), 'utf8');
const css = readFileSync(new URL('../../static/frontend_v1/css/calm-account.css', import.meta.url), 'utf8');

test('account and commerce routes are complete CALM renderer groups', () => {
  assert.match(read('profile.html'), /data-calm-page="profile"/);
  assert.match(read('profile.html'), /profile_fields\.html/);
  assert.match(read('profile.html'), /method="post" action="\{% url 'logout' %\}"/);
  for (const path of ['settings_account.html', 'settings_privacy.html', 'settings_billing.html', 'settings_capabilities.html']) {
    assert.match(read(path), /extends "frontend_v1\/settings_/);
    assert.match(read(path), /d2-settings-body/);
    assert.match(read(path), /calm\/account_assets\.html/);
  }
  for (const path of ['records/help.html', 'records/subscriptions.html', 'checkout/form.html', 'checkout/status.html']) {
    assert.match(read(path), /extends "frontend_v1\//);
    assert.match(read(path), /calm\/account_assets\.html/);
  }
});

test('payments follows K4 cards while preserving every canonical action', () => {
  const payments = read('records/subscriptions.html');
  assert.match(payments, /extends "frontend_v1\/records\/base\.html"/);
  assert.match(payments, /block records_intro[\s\S]*block records_body/);
  assert.match(payments, /data-calm-page="payments"[\s\S]*Chekingiz tekshirilmoqda/);
  assert.match(payments, /d2-subscription-card[\s\S]*d2-payment-facts[\s\S]*Navbatdagi to‘lov[\s\S]*Kirish huquqi[\s\S]*Qo‘shilgan sana/);
  assert.match(payments, /d2-difference-card[\s\S]*method="post" enctype="multipart\/form-data"[\s\S]*name="receipt_image" accept="image\/\*"/);
  assert.match(payments, /cohorts:difference_upload/);
  assert.match(payments, /cohorts:checkout_pending/);
  assert.match(payments, /cohorts:receipt_file/);
  assert.match(payments, /subscriptions:pricing/);
  assert.match(payments, /url 'courses'/);
  assert.match(payments, /url 'my_courses'/);
});

test('receipt status follows K7 steps while preserving every canonical branch', () => {
  const status = read('checkout/status.html');
  assert.match(status, /extends "frontend_v1\/calm\/platform\.html"/);
  assert.match(status, /data-calm-page="checkout-status"/);
  assert.match(status, /<ol class="d2-receipt-steps">[\s\S]*01[\s\S]*Guruh va tarif[\s\S]*02[\s\S]*Chek yuklandi[\s\S]*03[\s\S]*Administrator tasdig‘i/);
  assert.match(status, /receipt\.is_verified[\s\S]*not receipt\.receipt_image[\s\S]*receipt\.kind == 'difference'[\s\S]*access_open/);
  assert.match(status, /amount\|floatformat:"0g"/);
  assert.match(status, /discount_amount\|floatformat:"0g"/);
  assert.match(status, /promo_code_snapshot/);
  for (const route of ['cohorts:checkout_pending', 'cohorts:receipt_file', 'my_courses', 'subscriptions']) {
    assert.match(status, new RegExp(`url '${route}'`));
  }
});

test('CALM account CSS stays scoped and uses only approved breakpoints', () => {
  const rules = css.replace(/\/\*[\s\S]*?\*\//g, '');
  for (const selector of rules.matchAll(/(^|})\s*([^@][^{]+)\{/gm)) {
    if (selector[2].includes('@media')) continue;
    assert.match(selector[2], /^\s*\.s-calm\b/, `unscoped selector: ${selector[2].trim()}`);
  }
  const breakpoints = [...css.matchAll(/@media\s*\(width\s*<\s*(\d+)px\)/g)].map(match => Number(match[1]));
  assert.deepEqual([...new Set(breakpoints)], [900, 560]);
  assert.match(css, /\.d2-payments-body \.f-records-layout[\s\S]*grid-template-columns: minmax\(0, 1fr\)/);
  assert.match(css, /\.d2-profile-head > \.c-button \{ grid-column: 1 \/ -1; width: 100%; \}/);
  assert.match(css, /\.d2-account-page \{ width: min\(100%, 40rem\)/);
  assert.match(css, /\.d2-payments-body \.s-calm-main > \.f-records-stack \{ width: min\(100%, 45rem\)/);
});

test('dedicated CALM account asset stays within its internal budget', () => {
  const bytes = gzipSync(Buffer.from(css), {level: 9}).length;
  assert.ok(bytes <= 2400, `calm-account.css is ${bytes} gzip bytes`);
});
