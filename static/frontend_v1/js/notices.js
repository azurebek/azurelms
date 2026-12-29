"use strict";
// Server xabarlari: oddiysi 6 soniyada o'zi yo'qoladi, xato va ogohlantirish yopilguncha turadi.
// Sichqoncha yoki fokus ustida bo'lsa kutadi, o'qib ulgurilsin.
for (const notice of document.querySelectorAll('[data-notice]')) {
  const close = notice.querySelector('[data-notice-close]');
  const list = notice.parentElement;
  let timer;
  const leave = () => {
    clearTimeout(timer);
    notice.classList.add('is-leaving');
    setTimeout(() => { notice.remove(); if (!list.children.length) list.remove(); }, 300);
  };
  const wait = () => { clearTimeout(timer); timer = setTimeout(leave, 6000); };
  close.hidden = false;
  close.addEventListener('click', leave);
  if (notice.dataset.notice === 'auto') {
    for (const type of ['pointerenter', 'focusin']) notice.addEventListener(type, () => clearTimeout(timer));
    for (const type of ['pointerleave', 'focusout']) notice.addEventListener(type, wait);
    wait();
  }
}
