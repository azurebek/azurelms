(() => {
  const form = document.querySelector('[data-landing-media]');
  if (!form) return;
  const preview = form.querySelector('[data-media-preview]');
  const status = form.querySelector('[data-media-status]');
  const submit = form.querySelector('[data-media-publish]');
  const key = form.elements.namedItem('preview_key');
  let objectUrl;
  let generation = 0;

  function clearPreview() {
    generation++;
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    objectUrl = null;
    key.value = '';
    submit.hidden = true;
    preview.replaceChildren();
  }

  for (const field of ['operation', 'upload', 'previous']) {
    form.elements.namedItem(field).addEventListener('change', () => {
      clearPreview();
      status.textContent = '';
    });
  }

  form.addEventListener('submit', async event => {
    if (event.submitter?.value !== 'preview') return;
    event.preventDefault();
    clearPreview();
    const ticket = generation;
    const button = event.submitter;
    const data = new FormData(form, button);
    status.textContent = 'Fayl tekshirilmoqda…';
    button.disabled = true;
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
      const selected = form.elements.namedItem('upload').files[0];
      let url = result.url;
      if (result.name && selected) {
        objectUrl = URL.createObjectURL(selected);
        url = objectUrl;
      }
      if (url) {
        const video = result.operation === 'video' || result.is_video;
        const element = document.createElement(video ? 'video' : 'img');
        element.className = 'lc-hero-file';
        if (video) {
          element.controls = true;
          element.preload = 'metadata';
        } else {
          element.alt = 'Bosh sahifa rasmi namunasi';
        }
        element.src = url;
        element.addEventListener('error', () => {
          if (ticket !== generation) return;
          clearPreview();
          status.textContent = 'Brauzer faylni ocha olmadi. Boshqa fayl tanlang.';
        });
        preview.append(element);
      }
      key.value = result.key;
      submit.hidden = false;
      status.textContent = url ? 'Namuna tayyor. Ko‘rinishni tekshirib saqlang.' : 'Birinchi ekran mediasiz ko‘rinadi.';
    } catch {
      if (ticket === generation) status.textContent = 'Faylni tekshirib bo‘lmadi. Yana urinib ko‘ring.';
    } finally {
      button.disabled = false;
    }
  });
})();
