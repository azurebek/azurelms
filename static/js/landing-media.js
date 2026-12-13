(() => {
  const form = document.querySelector('[data-landing-media]');
  if (!form) return;
  const preview = form.querySelector('[data-media-preview]');
  const status = form.querySelector('[data-media-status]');
  const submit = form.querySelector('[data-media-publish]');
  const key = form.elements.namedItem('preview_key');
  const operation = form.elements.namedItem('operation');
  const upload = form.elements.namedItem('upload');
  const previous = form.elements.namedItem('previous');
  const transparency = form.elements.namedItem('transparency');
  const current = preview.firstElementChild?.cloneNode();
  let objectUrl;
  let generation = 0;

  function invalidate() {
    generation++;
    key.value = '';
    submit.hidden = true;
    status.textContent = '';
  }

  function clearPreview() {
    invalidate();
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    objectUrl = null;
    preview.replaceChildren();
  }

  function setTransparency(value) {
    preview.style.setProperty('--hero-transparency', value + '%');
    form.querySelector('output').value = value + '%';
  }

  function showFields() {
    const uploading = ['image', 'video'].includes(operation.value);
    form.querySelector('[data-upload-field]').hidden = !uploading;
    form.querySelector('[data-revision-field]').hidden = operation.value !== 'restore';
    upload.disabled = !uploading;
    previous.disabled = operation.value !== 'restore';
    if (transparency) {
      transparency.closest('.lc-transparency').hidden = !uploading && operation.value !== 'adjust';
      if (operation.value !== 'restore') setTransparency(transparency.value);
    }
  }

  function playSample(video) {
    if (video && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      video.muted = true;
      video.play().catch(() => {});
    }
  }

  showFields();
  if (transparency) {
    playSample(preview.querySelector('video'));
    transparency.addEventListener('input', () => {
      invalidate();
      setTransparency(transparency.value);
    });
  }
  operation.addEventListener('change', () => {
    clearPreview();
    showFields();
    upload.value = '';
    if (operation.value === 'adjust' && current) {
      preview.append(current.cloneNode());
      playSample(preview.querySelector('video'));
    }
  });
  previous.addEventListener('change', clearPreview);
  upload.addEventListener('change', () => {
    clearPreview();
    const file = upload.files[0];
    if (!file) return;
    operation.value = /\.(mp4|webm)$/i.test(file.name) ? 'video' : 'image';
    if (transparency) form.requestSubmit(form.querySelector('[value="preview"]'));
  });

  form.addEventListener('submit', async event => {
    if (event.submitter?.value !== 'preview') return;
    event.preventDefault();
    clearPreview();
    const ticket = generation;
    const button = event.submitter;
    const data = new FormData(form, button);
    status.textContent = 'Fayl tekshirilmoqda…';
    button.setAttribute('aria-busy', 'true');
    try {
      const response = await fetch(form.getAttribute('action') || location.href, {
        method: 'POST', body: data, credentials: 'same-origin',
        headers: {'Accept': 'application/json'}, signal: AbortSignal.timeout(90000),
      });
      const result = await response.json();
      if (ticket !== generation) return;
      if (!response.ok) {
        status.textContent = result.errors.join(' ');
        return;
      }
      const selected = upload.files[0];
      if (transparency) setTransparency(result.transparency);
      let url = result.url;
      if (result.name && selected) {
        objectUrl = URL.createObjectURL(selected);
        url = objectUrl;
      }
      if (url) {
        const video = result.operation === 'video' || result.is_video;
        const element = document.createElement(video ? 'video' : 'img');
        if (!transparency) element.className = 'lc-hero-file';
        if (video) {
          element.controls = !transparency;
          element.loop = Boolean(transparency);
          element.playsInline = true;
          element.preload = 'metadata';
        } else {
          element.alt = transparency ? '' : 'Bosh sahifa rasmi namunasi';
        }
        element.src = url;
        element.addEventListener('error', () => {
          if (ticket !== generation) return;
          clearPreview();
          status.textContent = 'Brauzer faylni ocha olmadi. Boshqa fayl tanlang.';
        });
        preview.append(element);
        if (video && transparency) playSample(element);
      }
      key.value = result.key;
      submit.hidden = false;
      const empty = transparency ? 'Fon olib tashlanadi.' : 'Yon media olib tashlanadi.';
      status.textContent = url ? 'Namuna tayyor. Ko‘rinishni tekshirib saqlang.' : empty;
    } catch {
      if (ticket === generation) status.textContent = 'Faylni tekshirib bo‘lmadi. Yana urinib ko‘ring.';
    } finally {
      button.removeAttribute('aria-busy');
    }
  });
})();
