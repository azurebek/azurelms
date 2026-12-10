"use strict";

document.querySelectorAll('[data-sit-programs]').forEach(programs => {
  const tabs = [...programs.querySelectorAll('[data-sit-tab]')];
  const panels = [...programs.querySelectorAll('[data-sit-panel]')];
  if (tabs.length < 2) return;

  programs.querySelector('[data-sit-tab-list]').setAttribute('role', 'tablist');
  tabs.forEach((tab, index) => {
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-controls', panels[index].id);
    panels[index].setAttribute('role', 'tabpanel');
    panels[index].tabIndex = 0;
  });

  function select(index) {
    tabs.forEach((tab, position) => {
      const current = position === index;
      tab.tabIndex = current ? 0 : -1;
      tab.setAttribute('aria-selected', String(current));
      panels[position].hidden = !current;
    });
  }

  tabs.forEach((tab, index) => {
    tab.addEventListener('click', event => {
      event.preventDefault();
      select(index);
    });
    tab.addEventListener('keydown', event => {
      const move = { ArrowLeft: index - 1, ArrowRight: index + 1, Home: 0, End: tabs.length - 1 };
      if (!Object.hasOwn(move, event.key)) return;
      event.preventDefault();
      const position = (move[event.key] + tabs.length) % tabs.length;
      select(position);
      tabs[position].focus();
    });
  });
  select(Math.max(0, tabs.findIndex(tab => tab.hash === window.location.hash)));
});
