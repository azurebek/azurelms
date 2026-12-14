(() => {
  "use strict";
  const root = document.querySelector("[data-calm-miniapp]");
  if (!root) return;
  const telegram = window.Telegram?.WebApp;
  const close = root.querySelector("[data-mini-close]");
  if (!telegram) {
    if (close) close.hidden = true;
    return;
  }
  const applyTheme = () => {
    document.documentElement.dataset.theme = telegram.colorScheme === "dark" ? "dark" : "light";
  };
  try {
    telegram.ready?.();
    telegram.expand?.();
    telegram.onEvent?.("themeChanged", applyTheme);
    applyTheme();
    if (root.dataset.backUrl) {
      telegram.BackButton?.onClick(() => window.location.assign(root.dataset.backUrl));
      telegram.BackButton?.show();
    } else {
      telegram.BackButton?.hide();
    }
  } catch {
    // The same routes and links work in older WebViews.
  }
  close?.addEventListener("click", () => telegram.close?.());
})();
