"use strict";
// Naqsh devoridagi so'zlar: bosilganda o'zbekchasi turkchaga aylanadi. Bir vaqtda bittasi ochiq.
// O'zi almashib turishi faqat harakatga ruxsat berilganda va odam devorga tegmaguncha.
const wall = document.querySelector('[data-home-words]');
if (wall) {
  const words = [...wall.querySelectorAll('[data-home-word]')];
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  let lit = -1, timer = 0;
  const show = index => {
    lit = index;
    words.forEach((word, position) => word.setAttribute('aria-pressed', String(position === index)));
  };
  const stop = () => { clearInterval(timer); timer = 0; };
  words.forEach((word, index) => word.addEventListener('click', () => { stop(); show(lit === index ? -1 : index); }));
  wall.addEventListener('focusin', stop);
  reduced.addEventListener('change', () => { if (reduced.matches) stop(); });
  if (words.length > 1 && !reduced.matches) {
    show(0);
    timer = setInterval(() => { if (!document.hidden) show((lit + 1) % words.length); }, 3200);
  }
}
