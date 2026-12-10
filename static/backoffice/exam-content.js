(() => {
  "use strict";
  const form = document.querySelector("[data-exam-content-form]");
  if (!form) return;

  function display(name, shown) {
    const field = form.querySelector(`[data-exam-content-field="${name}"]`);
    if (field && !field.querySelector(".errorlist, [aria-invalid=true]")) field.hidden = !shown;
  }

  const type = form.querySelector("[data-exam-task-type]");
  if (type) {
    const draw = () => {
      const textual = ["text_input", "structured_gap_fill", "diagram_label"].includes(type.value);
      const choices = ["single_choice", "multiple_choice"].includes(type.value);
      display("max_selections_per_item", type.value === "multiple_choice");
      display("max_words_per_answer", textual);
      display("allow_option_reuse", type.value === "matching");
      display("case_sensitive_grading", !choices);
      display("punctuation_sensitive", !choices);
      display("diagram_upload", type.value === "diagram_label");
      display("diagram_alt", type.value === "diagram_label");
    };
    type.addEventListener("change", draw);
    draw();
  }

  const section = form.querySelector("[data-exam-section-type]");
  if (section) {
    const draw = () => {
      display("reading_text", section.value === "reading");
      display("media_url", section.value === "listening");
      display("audio_play_limit", section.value === "listening");
      display("audio_upload", section.value === "listening");
    };
    section.addEventListener("change", draw);
    draw();
  }
})();
