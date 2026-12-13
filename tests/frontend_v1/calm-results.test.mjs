import assert from 'node:assert/strict';
import test from 'node:test';
import {readFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';

const read = path => readFileSync(new URL(`../../templates/frontend_v1/calm/${path}`, import.meta.url), 'utf8');
const css = readFileSync(new URL('../../static/frontend_v1/css/calm-pages.css', import.meta.url), 'utf8');

test('results renderers wrap canonical contracts behind CALM', () => {
  for (const [path, marker] of [['exams/center.html', 'exam-center'], ['exams/result.html', 'exam-result']]) {
    const template = read(path);
    assert.match(template, /extends "frontend_v1\/calm\/platform\.html"/);
    assert.match(template, new RegExp(`data-calm-page="${marker}"`));
    assert.match(template, /calm\/page_assets\.html/);
  }
  assert.match(read('exams/attempt.html'), /extends "frontend_v1\/exams\//);
  assert.match(read('exams/attempt.html'), /calm\/page_assets\.html/);
  for (const path of ['records/certificates.html', 'records/attendance.html', 'records/leaderboard.html']) {
    assert.match(read(path), /extends "frontend_v1\/records\//);
    assert.match(read(path), /d2-results-body/);
  }
  for (const path of ['certificates/detail.html', 'certificates/appendix.html']) {
    assert.match(read(path), /extends "frontend_v1\/certificates\//);
    assert.match(read(path), /d2-certificate-body/);
  }
});

test('exam center preserves K5 state and action branches', () => {
  const center = read('exams/center.html');
  assert.match(center, /latest_result\.is_reviewed[\s\S]*latest_attempt\.is_completed[\s\S]*latest_attempt/);
  assert.match(center, /O‘tdingiz[\s\S]*O‘tmadingiz[\s\S]*Tekshiruv kutilmoqda[\s\S]*Davom etmoqda/);
  assert.match(center, /url 'exam_result'[\s\S]*url 'exam_detail'[\s\S]*url 'my_courses'/);
  assert.match(center, /section_count[\s\S]*total_time_limit_minutes[\s\S]*attempts_used/);
});

test('exam result preserves K6 truth states reviews and canonical links', () => {
  const result = read('exams/result.html');
  assert.match(result, /result\.is_reviewed[\s\S]*result\.details_unavailable/);
  assert.match(result, /section_reviews[\s\S]*result\.review_notes[\s\S]*feedback_answers/);
  assert.match(result, /can_retake[\s\S]*course_certificate/);
  for (const route of ['exam_center', 'exam_result', 'exam_detail', 'certificate_detail', 'certificates', 'course_detail']) {
    assert.match(result, new RegExp(`url '${route}'`));
  }
  assert.match(result, /Ustoz tekshiruvi kutilmoqda[\s\S]*Holatni yangilash/);
});

test('exam attempt is a focus page and certificate remains neutral for print', () => {
  assert.match(read('exams/attempt.html'), /d2-focus-shell/);
  assert.match(css, /\.d2-focus-shell \.s-calm-sidebar \{ display: none; \}/);
  assert.match(css, /\.d2-certificate-body \.f-certificate-document \{[^}]*background: white;/);
  const certificateCss = readFileSync(new URL('../../static/frontend_v1/css/certificates.css', import.meta.url), 'utf8');
  assert.match(certificateCss, /@media print/);
  assert.match(certificateCss, /background: white/);
});

test('results use sketch widths and a single decision column', () => {
  assert.match(css, /\.d2-results-body \.s-calm-main > \.f-records-stack \{ width: min\(100%, 40rem\)/);
  assert.match(css, /\.d2-exam-center-body \.d2-page\[data-calm-page="exam-center"\] \{ width: min\(100%, 45rem\)/);
  assert.match(css, /\.d2-exam-result-body \.d2-page\[data-calm-page="exam-result"\] \{ width: min\(100%, 42\.5rem\)/);
  assert.match(css, /\.d2-results-body \.f-records-layout \{ grid-template-columns: minmax\(0, 1fr\)/);
});

test('shared CALM page asset remains inside its internal budget after results', () => {
  const bytes = gzipSync(Buffer.from(css), {level: 9}).length;
  assert.ok(bytes <= 4300, `calm-pages.css is ${bytes} gzip bytes`);
});
