import { uploadPhoto } from "./api.js";
import { refresh } from "./state.js";
import { showToast } from "./toast.js";

export function setUpUpload(button) {
  const input = button.querySelector("input");
  const label = button.querySelector("span");
  const labelText = label.textContent;

  input.addEventListener("change", async () => {
    const files = [...input.files];
    if (files.length === 0) return;

    const errors = [];
    input.disabled = true;
    for (const [index, file] of files.entries()) {
      label.textContent = `Wysyłam ${index + 1} z ${files.length}…`;
      try {
        await uploadPhoto(file);
      } catch (error) {
        errors.push(`${file.name}: ${error.message}`);
      }
    }
    input.disabled = false;
    input.value = "";
    label.textContent = labelText;

    await refresh();
    showToast(errors.length > 0 ? errors.join("\n") : "Dodano.");
  });
}
