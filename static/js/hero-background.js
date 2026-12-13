(() => {
  const button = document.querySelector('.hero-stage .hero-motion');
  if (!button) return;
  const video = button.closest('.hero-stage').querySelector('.hero-backdrop video');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  function updateLabel() {
    button.textContent = video.paused ? 'Fon videosini ijro etish' : 'Fon videosini to‘xtatish';
  }
  function play() {
    video.play().catch(updateLabel);
  }
  video.addEventListener('play', updateLabel);
  video.addEventListener('pause', updateLabel);
  video.addEventListener('error', () => { button.hidden = true; });
  button.hidden = Boolean(video.error);
  button.addEventListener('click', () => {
    if (video.paused) play();
    else video.pause();
  });
  reducedMotion.addEventListener('change', () => {
    if (reducedMotion.matches) video.pause();
  });
  if (!reducedMotion.matches) play();
})();
