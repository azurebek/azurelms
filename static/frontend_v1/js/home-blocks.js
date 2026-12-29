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
  // Kichik ekranda devorning pastki qatorlari yashirin: navbat faqat ko'rinib turgan so'zlarda yuradi.
  const next = () => {
    for (let step = 1; step <= words.length; step += 1) {
      const index = (lit + step) % words.length;
      if (words[index].offsetParent) return show(index);
    }
  };
  if (words.length > 1 && !reduced.matches) {
    next();
    timer = setInterval(() => { if (!document.hidden) next(); }, 3200);
  }
}
