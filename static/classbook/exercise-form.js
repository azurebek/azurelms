(() => {
  const kind = document.querySelector('[data-exercise-kind]');
  const help = document.getElementById('definitionHelp');
  const mapNode = document.getElementById('exerciseHelpMap');
  if (!kind || !help || !mapNode) return;
  const helpMap = JSON.parse(mapNode.textContent);
  const update = () => { help.textContent = helpMap[kind.value] || 'Mashq ma’lumotlarini kiriting.'; };
  kind.addEventListener('change', update);
  update();

  const preview = document.querySelector('[data-exercise-preview]');
  const prompt = kind.form?.elements.namedItem('prompt');
  if (preview && prompt) {
    const updatePreview = () => { preview.textContent = prompt.value; };
    prompt.addEventListener('input', updatePreview);
    updatePreview();
    document.querySelector('[data-exercise-preview-link]')?.addEventListener('click', () => {
      preview.closest('details').open = true;
    });
  }
})();
