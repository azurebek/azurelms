import {add, addable, canMove, isPinned, move, patchBlock, remove, same, setCell, setField, setSeo, specOf} from './home-model.mjs';

const SAVE_DELAY = 700;
const app = document.querySelector('#home-editor');
if (app) start(app);

function start(root) {
  const $ = selector => root.querySelector(selector);
  const $$ = selector => [...root.querySelectorAll(selector)];
  const read = id => JSON.parse(document.getElementById(id).textContent);
  const catalog = read('home-catalog');
  const panel = $('[data-panel]'), frame = $('[data-frame]');

  let server = read('home-state');     // oxirgi tasdiqlangan server holati
  let value = server.value;            // ekrandagi hujjat
  let selected = null;                 // blok id, 'seo' yoki null (ro'yxat)
  let timer = 0, saving = null, blocked = false, failed = false, previewRun = 0, pickImage = null;

  // --- DOM yordamchilari: matn faqat textContent orqali ---------------------------------------
  function node(tag, props = {}, ...children) {
    const element = document.createElement(tag);
    for (const [key, item] of Object.entries(props)) {
      if (item === undefined || item === null || item === false) continue;
      if (key === 'text') element.textContent = item;
      else if (key.startsWith('on')) element.addEventListener(key.slice(2), item);
      else if (key === 'value' || key === 'checked') element[key] = item;
      else element.setAttribute(key, item === true ? '' : item);
    }
    element.append(...children.filter(Boolean));
    return element;
  }
  // `replaceChildren(null)` ekranga "null" deb yozadi — bo'sh qismlar oldin tashlanadi.
  const fill = (...children) => panel.replaceChildren(...children.filter(Boolean));
  const button = (text, onclick, extra = {}) => node('button', {type: 'button', class: 'ws-button ws-button-small', text, onclick, ...extra});
  // Brauzerlarda o'zbekcha oy nomlari yo'q ("M12 29" chiqadi) — nomlar shu yerda.
  const MONTHS = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'];
  const when = iso => {
    const date = new Date(iso);
    return `${date.getDate()}-${MONTHS[date.getMonth()]} ${date.getFullYear()}, ${date.toTimeString().slice(0, 5)}`;
  };
  const block = id => value.blocks.find(item => item.id === id);
  const dialog = name => $(`[data-dialog="${name}"]`);

  // --- server ---------------------------------------------------------------------------------
  class ServerError extends Error {
    constructor(body, status) { super(body.message); Object.assign(this, {code: body.code, details: body.details, status}); }
  }
  async function request(url, options = {}) {
    const response = await fetch(url, {credentials: 'same-origin', cache: 'no-store', ...options,
      headers: {'X-CSRFToken': $('[name=csrfmiddlewaretoken]').value, Accept: 'application/json', ...options.headers}});
    if (response.ok) return response;
    let body = {};
    try { body = (await response.json()).error; } catch { /* JSON bo'lmagan xato (masalan, 502) */ }
    throw new ServerError({message: 'Server javob bermadi. Birozdan keyin qayta urinib ko‘ring.', ...body}, response.status);
  }
  const command = async (name, payload) => (await request(root.dataset.commandUrl, {
    method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({command: name, payload}),
  })).json();

  function showError(error) {
    // Tarmoq uzilsa brauzer inglizcha xabar beradi — egasiga tushunarli matn chiqadi.
    const stale = error.code === 'stale';
    $('[data-error-text]').textContent = error instanceof ServerError ? error.message : 'Internet aloqasi uzildi. Yozganingiz shu oynada turibdi.';
    const action = $('[data-error-action]');
    action.hidden = false;
    action.textContent = stale ? 'Yangi holatni ochish' : 'Qayta urinish';
    action.onclick = () => { if (stale) { leaving = true; location.reload(); } else { clearError(); schedule(0); } };
    $('[data-error]').hidden = false;
    if (error.details?.block && block(error.details.block)) select(error.details.block);
  }
  function clearError() { failed = false; $('[data-error]').hidden = true; }

  // --- saqlash navbati: bir vaqtda bitta so'rov, oxirgi holat yutadi ----------------------------
  const dirty = () => !same(value, server.value);
  function change(next, {redraw = false} = {}) {
    value = next;
    if (redraw) draw();
    drawStatus();
    schedule(SAVE_DELAY);
  }
  function schedule(delay) {
    clearTimeout(timer);
    if (!blocked) timer = setTimeout(save, delay);
  }
  async function save() {
    clearTimeout(timer);
    if (saving) { await saving; if (!dirty() || failed) return; }
    if (blocked || !dirty()) return;
    const sent = value;
    saving = (async () => {
      try {
        server = await command('save', {value: sent, revision: server.revision});
        clearError();
        refreshPreview();
      } catch (error) {
        failed = true;
        // Eskirgan oyna boshqa hech narsa yozmaydi: aks holda yangi ishni bosib ketardi.
        blocked = error.code === 'stale' || error.status === 403;
        showError(error);
      }
    })();
    drawStatus();
    await saving;
    saving = null;
    drawStatus();
    drawProblems();
    if (dirty() && !failed) schedule(SAVE_DELAY);
  }
  async function settle() { await save(); if (dirty() && !failed) await save(); return !dirty() && !failed; }
  function adopt(state) {
    server = state; value = state.value; clearError();
    if (selected && selected !== 'seo' && !block(selected)) selected = null;
    draw(); drawStatus(); refreshPreview();
  }
  async function run(name, payload) {
    if (!await settle()) return false;
    try { adopt(await command(name, {...payload, revision: server.revision})); return true; }
    catch (error) { if (error.code === 'stale') blocked = true; showError(error); return false; }
  }

  // --- holat satri ----------------------------------------------------------------------------
  function drawStatus() {
    const count = server.changes.length;
    $('[data-status]').textContent = failed ? 'Oxirgi o‘zgarish saqlanmadi' : saving || dirty() ? 'Saqlanmoqda…'
      : count ? `Qoralama saqlandi, saytga chiqmagan o‘zgarish: ${count} ta`
      : server.published.number ? `Saytdagi nashr: ${when(server.published.created_at)}` : 'Hali nashr qilinmagan';
    // Birinchi nashrgacha standart mazmunni ham bitta o'zgarishsiz chiqarib bo'lmaydi — u allaqachon ko'rinadi.
    $('[data-open="publish"]').disabled = blocked || (!count && !dirty());
    $('[data-discard]').disabled = blocked || (!count && !dirty());
  }

  // --- chap panel: ro'yxat --------------------------------------------------------------------
  function drawList() {
    const items = value.blocks.map(item => {
      const spec = specOf(catalog, item.type), title = (item.fields.title || item.fields.text || '').trim();
      const step = (delta, symbol, text) => node('button', {type: 'button', class: 'he-step', 'aria-label': `${spec.label} blokini ${text}`,
        disabled: !canMove(value, item.id, delta), text: symbol, 'data-step': `${item.id}:${delta}`, onclick: () => {
          change(move(value, item.id, delta), {redraw: true});
          // Chetga yetganda tugma o'chadi — fokus qarama-qarshi tugmaga o'tadi, yo'qolmaydi.
          const again = panel.querySelector(`[data-step="${item.id}:${delta}"]`);
          (again.disabled ? panel.querySelector(`[data-step="${item.id}:${-delta}"]`) : again)?.focus();
        }});
      return node('li', {class: `he-row${item.visible ? '' : ' is-hidden'}`, 'data-row': item.id},
        node('button', {type: 'button', class: 'he-row__main', onclick: () => select(item.id, {scroll: true})},
          node('strong', {text: spec.label}), node('span', {text: item.visible ? title && title !== spec.label ? title : spec.hint : 'Yashirilgan'}),
          node('em', {class: 'he-row__problem', 'data-problem-for': item.id, hidden: true, text: 'To‘ldirish kerak'})),
        isPinned(item) ? null : node('span', {class: 'he-row__steps'}, step(-1, '↑', 'tepaga surish'), step(1, '↓', 'pastga surish')));
    });
    fill(
      node('div', {class: 'he-panel__head'}, node('h2', {text: 'Bloklar'}),
        button('+ Blok qo‘shish', openAdd, {disabled: value.blocks.length >= catalog.max_blocks})),
      node('ol', {class: 'he-list'}, ...items),
      node('button', {type: 'button', class: 'he-row he-row__main', onclick: () => select('seo')},
        node('strong', {text: 'Google’dagi ko‘rinishi'}), node('span', {text: value.seo.title || 'Sarlavha yozilmagan'})));
    drawProblems();
  }
  function drawProblems() {
    const incomplete = dirty() ? new Set() : new Set(server.problems.map(item => item.block));
    panel.querySelectorAll('[data-problem-for]').forEach(item => { item.hidden = !incomplete.has(item.dataset.problemFor); });
    panel.querySelectorAll('[data-field-problem]').forEach(item => {
      const found = !dirty() && server.problems.find(problem => problem.block === selected && problem.field === item.dataset.fieldProblem);
      item.hidden = !found; item.textContent = found ? found.message : '';
    });
  }

  // --- chap panel: bitta blok -----------------------------------------------------------------
  const control = (field, current, onchange, label) => {
    const common = {'aria-label': label, maxlength: field.max, value: current, oninput: event => onchange(event.target.value)};
    return field.kind === 'area' ? node('textarea', {rows: field.max > 500 ? 7 : 3, ...common})
      : node('input', {type: field.kind === 'youtube' ? 'url' : 'text', ...common});
  };
  function choices(name, options, current, onchange) {
    return node('div', {class: 'he-choices'}, ...options.map(([key, label]) => node('label', {},
      node('input', {type: 'radio', name, value: key, checked: key === current, onchange: () => onchange(key)}), node('span', {text: label}))));
  }
  function fieldNode(item, field) {
    const current = item.fields[field.key], set = (next, options) => change(setField(value, item.id, field.key, next), options);
    const wrap = (tag, ...children) => node(tag, {class: 'he-field'}, node(tag === 'fieldset' ? 'legend' : 'span', {text: field.label}), ...children,
      field.help ? node('small', {text: field.help}) : null, node('p', {class: 'he-problem', 'data-field-problem': field.key, hidden: true}));
    if (field.kind === 'bool') return node('div', {class: 'he-field'}, node('label', {class: 'he-check'},
      node('input', {type: 'checkbox', checked: current, onchange: event => set(event.target.checked)}), node('span', {text: field.label})),
      field.help ? node('small', {text: field.help}) : null);
    if (field.kind === 'choice') return wrap('fieldset', choices(field.key, field.options, current, next => set(next, {redraw: true})));
    if (field.kind === 'link') return wrap('label', node('select', {onchange: event => set(event.target.value)},
      ...catalog.links.map(([key, label]) => node('option', {value: key, text: label, selected: key === current}))));
    if (field.kind === 'image') {
      const image = server.images.find(row => row.id === current);
      return wrap('fieldset', image ? node('img', {class: 'he-thumb', src: image.url, alt: image.alt}) : null,
        node('div', {class: 'he-inline'}, button(image ? 'Almashtirish' : 'Rasm tanlash', () => openImages(id => set(id, {redraw: true}))),
          image ? button('Olib tashlash', () => set(null, {redraw: true})) : null));
    }
    if (field.kind === 'rows') return wrap('fieldset',
      ...current.map((cells, row) => node('div', {class: 'he-item'}, ...field.columns.map((column, position) =>
        // Qiymat har safar joriy hujjatdan olinadi: qator qayta chizilmasdan bir necha katak o'zgaradi.
        control(column, cells[position], next => set(setCell(block(item.id).fields[field.key], row, position, next)), `${row + 1}-qator, ${column.label}`)),
        button('O‘chirish', () => set(current.length ? block(item.id).fields[field.key].toSpliced(row, 1) : [], {redraw: true}), {'aria-label': `${row + 1}-qatorni o‘chirish`}))),
      button('+ Qator qo‘shish', () => {
        set([...block(item.id).fields[field.key], field.columns.map(() => '')], {redraw: true});
        [...panel.querySelectorAll(`[data-rows="${field.key}"] .he-item`)].at(-1)?.querySelector('input,textarea')?.focus();
      }, {disabled: current.length >= field.max}));
    return wrap('label', control(field, current, next => set(next)));
  }
  function drawBlock(item) {
    const spec = specOf(catalog, item.type), hero = item.type === 'hero';
    const fields = spec.fields.map(field => { const element = fieldNode(item, field); if (field.kind === 'rows') element.dataset.rows = field.key; return element; });
    fill(
      node('div', {class: 'he-panel__head'}, button('← Bloklar', () => select(null)), node('h2', {text: spec.label, tabindex: '-1', 'data-panel-title': true})),
      hero ? null : node('label', {class: 'he-check'}, node('input', {type: 'checkbox', checked: item.visible,
        onchange: event => change(patchBlock(value, item.id, {visible: event.target.checked}))}), node('span', {text: 'Saytda ko‘rinsin'})),
      spec.source ? node('p', {class: 'he-source'}, node('span', {text: `${spec.source.text} `}), spec.source.url ? node('a', {class: 'ws-link', href: spec.source.url, target: '_blank', rel: 'noopener', text: spec.source.label}) : null) : null,
      ...fields,
      spec.toned ? node('fieldset', {class: 'he-field'}, node('legend', {text: 'Blok foni'}),
        choices('tone', catalog.tones, item.tone, tone => change(patchBlock(value, item.id, {tone})))) : null,
      hero ? null : button('Blokni o‘chirish', () => { selected = null; change(remove(value, item.id), {redraw: true}); }, {class: 'ws-button ws-button-small he-danger'}));
    drawProblems();
  }
  function drawSeo() {
    fill(node('div', {class: 'he-panel__head'}, button('← Bloklar', () => select(null)), node('h2', {text: 'Google’dagi ko‘rinishi', tabindex: '-1', 'data-panel-title': true})),
      ...catalog.seo.map(field => node('label', {class: 'he-field'}, node('span', {text: field.label}),
        control(field, value.seo[field.key], next => change(setSeo(value, field.key, next))))));
  }
  function draw() {
    if (selected === 'seo') drawSeo();
    else if (selected && block(selected)) drawBlock(block(selected));
    else { selected = null; drawList(); }
    markFrame();
  }
  function select(id, {scroll = false} = {}) {
    const previous = selected;
    selected = id; draw(); panel.scrollTop = 0;
    if (id) panel.querySelector('[data-panel-title]')?.focus({preventScroll: true});
    else panel.querySelector(`[data-row="${previous}"] .he-row__main`)?.focus();
    if (scroll) reveal();
  }

  // --- namuna: skriptsiz iframe, ayni server shabloni --------------------------------------------
  async function refreshPreview() {
    const run = ++previewRun, top = frame.contentWindow?.scrollY || 0;
    try {
      const html = await (await request(root.dataset.previewUrl, {headers: {Accept: 'text/html'}})).text();
      if (run !== previewRun) return;
      frame.onload = () => {
        const inside = frame.contentDocument;
        // Namunadagi havola saytni ochmaydi — bosilgan blok tahrirga ochiladi.
        inside.addEventListener('click', event => {
          event.preventDefault();
          const id = event.target.closest('[data-home-block]')?.dataset.homeBlock;
          if (id && block(id)) { select(id); showPane('edit'); }
        }, true);
        inside.addEventListener('submit', event => event.preventDefault(), true);
        frame.contentWindow.scrollTo(0, top); markFrame();
      };
      frame.srcdoc = html;
    } catch (error) { if (run === previewRun) showError(error); }
  }
  const inFrame = id => id && frame.contentDocument?.querySelector(`[data-home-block="${CSS.escape(id)}"]`);
  function markFrame() {
    frame.contentDocument?.querySelectorAll('[data-home-block]').forEach(item => { item.style.outline = ''; });
    const target = inFrame(selected);
    if (target) { target.style.outline = '4px solid #22b8c7'; target.style.outlineOffset = '-4px'; }
  }
  // Faqat namuna siljiydi: `scrollIntoView` iframe ichidan tashqi sahifani ham tortib ketadi.
  function reveal() {
    const target = inFrame(selected), view = frame.contentWindow;
    if (target) view.scrollTo(0, target.getBoundingClientRect().top + view.scrollY);
  }

  // --- oynalar ---------------------------------------------------------------------------------
  function openAdd() {
    $('[data-add-list]').replaceChildren(...addable(value, catalog).map(spec => node('button', {type: 'button', onclick: () => {
      const result = add(value, catalog, spec.type, null);
      dialog('add').close(); change(result.value); select(result.id);
    }}, node('strong', {text: spec.label}), node('span', {text: spec.hint}))));
    dialog('add').showModal();
  }
  function openHistory() {
    $('[data-history]').replaceChildren(...(server.history.length ? server.history.map(item => node('article', {class: 'he-version'},
      node('div', {}, node('strong', {text: item.number ? `${item.number}-nashr` : 'Boshlang‘ich ko‘rinish'}), node('span', {text: [when(item.created_at), item.actor].filter(Boolean).join(', ')})),
      item.number ? node('p', {text: item.reason}) : null,
      item.changes.length ? node('small', {text: item.changes.join(' · ')}) : null,
      item.number === server.published.number ? node('span', {class: 'ws-badge ws-badge-success', text: 'Saytda'})
        : button('Qoralamaga qo‘yish', async () => {
          if ((server.changes.length || dirty()) && !confirm('Hozirgi qoralama o‘rniga shu nashr qo‘yiladi. Davom etamizmi?')) return;
          dialog('history').close(); await run('restore', {number: item.number});
        }))) : [node('p', {class: 'ws-muted', text: 'Hali nashr qilinmagan.'})]));
    dialog('history').showModal();
  }
  async function openPublish() {
    if (!await settle()) return;
    const problem = server.problems[0];
    if (problem) { select(problem.block, {scroll: true}); return; }
    if (!server.changes.length) return;
    $('[data-changes]').replaceChildren(...server.changes.map(text => node('li', {text})));
    dialog('publish').showModal();
  }
  function openImages(done) {
    pickImage = done;
    $('[data-images]').replaceChildren(...server.images.map(image => node('button', {type: 'button', 'aria-label': image.alt || 'Rasm', onclick: () => { dialog('image').close(); done(image.id); }},
      node('img', {src: image.url, alt: '', loading: 'lazy'}))));
    dialog('image').showModal();
  }
  $('[data-publish-form]').addEventListener('submit', async event => {
    event.preventDefault();
    const form = event.currentTarget, submit = form.querySelector('[type=submit]');
    submit.disabled = true;
    await run('publish', {reason: form.elements.reason.value, confirmed: form.elements.confirmed.checked});
    submit.disabled = false; form.reset(); dialog('publish').close();
  });
  $('[data-image-form]').addEventListener('submit', async event => {
    event.preventDefault();
    const form = event.currentTarget, submit = form.querySelector('[type=submit]');
    submit.disabled = true;
    try {
      const image = await (await request(root.dataset.imageUrl, {method: 'POST', body: new FormData(form)})).json();
      server.images = [image, ...server.images.filter(row => row.id !== image.id)];
      form.reset(); dialog('image').close(); pickImage(image.id);
    } catch (error) { dialog('image').close(); showError(error); }
    submit.disabled = false;
  });
  $$('[data-close]').forEach(item => item.addEventListener('click', () => item.closest('dialog').close()));
  $('[data-open="history"]').addEventListener('click', openHistory);
  $('[data-open="publish"]').addEventListener('click', openPublish);
  $('[data-discard]').addEventListener('click', async () => {
    if (confirm('Saytga chiqmagan barcha o‘zgarishlar bekor qilinadi. Davom etamizmi?')) await run('discard', {});
  });

  // --- ko'rinish --------------------------------------------------------------------------------
  function showPane(name) {
    $('.he-grid').dataset.activePane = name;
    $$('[data-pane]').forEach(item => item.setAttribute('aria-pressed', String(item.dataset.pane === name)));
  }
  $$('[data-pane]').forEach(item => item.addEventListener('click', () => showPane(item.dataset.pane)));
  $$('[data-device]').forEach(item => item.addEventListener('click', () => {
    $('[data-frame-box]').dataset.size = item.dataset.device;
    $$('[data-device]').forEach(other => other.setAttribute('aria-pressed', String(other === item)));
    fit();
  }));
  // Kompyuter namunasi haqiqiy 1280px kenglikda chiziladi va panelga sig'dirib kichraytiriladi.
  function fit() {
    const box = $('[data-frame-box]'), width = box.dataset.size === 'phone' ? 390 : 1280;
    const scale = Math.min(1, box.clientWidth / width);
    Object.assign(frame.style, {width: `${width}px`, height: `${box.clientHeight / scale}px`, transform: `scale(${scale})`,
      left: `${Math.max(0, (box.clientWidth - width * scale) / 2)}px`});
  }
  new ResizeObserver(fit).observe($('[data-frame-box]'));
  let leaving = false;
  window.addEventListener('beforeunload', event => { if (dirty() && !leaving) event.preventDefault(); });

  draw(); drawStatus(); refreshPreview();
}
