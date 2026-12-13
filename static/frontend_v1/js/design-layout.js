"use strict";

const designPanes = document.querySelector('[data-design-panes]');
if (designPanes) {
  const root = designPanes.closest('#design-workspace');
  const buttons = [...designPanes.querySelectorAll('[data-design-pane]')];
  function select(pane) {
    root.dataset.designActivePane = pane;
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.designPane === pane));
  }
  for (const button of buttons) button.addEventListener('click', () => select(button.dataset.designPane));
  select('edit');
  designPanes.hidden = false;
}
