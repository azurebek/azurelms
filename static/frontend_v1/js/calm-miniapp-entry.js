(() => {
  "use strict";

  const root = document.querySelector("[data-miniapp-entry]");
  if (!root) return;
  const telegram = window.Telegram?.WebApp;
  const spinner = root.querySelector("[data-mini-spinner]");
  const title = root.querySelector("[data-mini-entry-title]");
  const message = root.querySelector("[data-mini-entry-message]");
  const csrf = root.querySelector("[name=csrfmiddlewaretoken]");

  const showMessage = text => {
    spinner.hidden = true;
    title.hidden = false;
    message.textContent = text;
  };

  root.querySelector("[data-mini-close]")?.addEventListener("click", () => telegram?.close?.());
  if (!root.dataset.nonce) return;
  if (!telegram?.initData || !csrf?.value) {
    showMessage("Mini App’ni Telegram botidan oching yoki brauzerda davom eting.");
    return;
  }

  const start = async () => {
    try {
      telegram.ready?.();
      telegram.expand?.();
      const response = await fetch(root.dataset.authUrl, {
        method: "POST",
        credentials: "same-origin",
        headers: {"Content-Type": "application/json", "X-CSRFToken": csrf.value},
        body: JSON.stringify({init_data: telegram.initData, nonce: root.dataset.nonce}),
      });
      const payload = await response.json();
      if (response.ok && payload.status === "success") {
        window.location.replace(payload.redirect);
        return;
      }
      showMessage(payload.message || "Kirishda xatolik. Botdan Mini App’ni qayta oching.");
    } catch {
      showMessage("Kirishda uzilish bo‘ldi. Botdan Mini App’ni qayta oching.");
    }
  };
  start();
})();
