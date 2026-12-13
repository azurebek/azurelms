"use strict";

const focusedExam = document.querySelector('.d2-exam-attempt-body [data-exam-attempt]');
if (focusedExam) {
  const questions = [...focusedExam.querySelectorAll('[data-focus-question]')];
  const links = [...focusedExam.querySelectorAll('.d2-exam-map a')];
  const sections = [...focusedExam.querySelectorAll('[data-focus-section]')];
  const previous = focusedExam.querySelector('[data-focus-previous]');
  const next = focusedExam.querySelector('[data-focus-next]');
  const position = focusedExam.querySelector('[data-focus-position]');
  let active = 0;

  function show(index, moveFocus = false) {
    if (index < 0 || index >= questions.length) return;
    active = index;
    const current = questions[index];
    for (const question of questions) question.hidden = question !== current;
    for (const section of sections) section.hidden = section.dataset.focusSection !== current.dataset.focusQuestion;
    links.forEach((link, number) => {
      if (number === index) link.setAttribute('aria-current', 'step');
      else link.removeAttribute('aria-current');
    });
    previous.disabled = index === 0;
    next.disabled = index === questions.length - 1;
    position.textContent = `${index + 1}-savol, ${questions.length} tadan`;
    if (moveFocus) {
      current.tabIndex = -1;
      current.focus();
    }
  }

  if (questions.length && links.length === questions.length) {
    const fragment = () => questions.findIndex(question => `#${question.id}` === location.hash);
    show(Math.max(0, fragment()));
    focusedExam.querySelector('[data-focus-navigation]').hidden = false;
    links.forEach((link, index) => link.addEventListener('click', event => {
      event.preventDefault();
      history.replaceState(null, '', link.hash);
      show(index, true);
    }));
    window.addEventListener('hashchange', () => show(fragment(), true));
    previous.addEventListener('click', () => links[active - 1]?.click());
    next.addEventListener('click', () => links[active + 1]?.click());
  }
}
