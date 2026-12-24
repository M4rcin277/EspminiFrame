import { uploadPhoto } from "./api.js";
import { refresh } from "./state.js";
import { showToast } from "./toast.js";

const buttons = document.querySelectorAll(".upload");
const dropZone = document.querySelector("#drop-zone");
let uploading = false;

export function setUpUpload() {
  for (const button of buttons) {
    const input = button.querySelector("input");
    input.addEventListener("change", async () => {
      await uploadAll([...input.files]);
      input.value = ""; // można wybrać ten sam plik jeszcze raz
    });
  }

  document.addEventListener("dragstart", (event) => event.preventDefault());
  document.addEventListener("dragover", (event) => {
    event.preventDefault();
    dropZone.hidden = false;
  });
  document.addEventListener("dragleave", (event) => {
    if (!event.relatedTarget) dropZone.hidden = true;
  });
  document.addEventListener("drop", (event) => {
    event.preventDefault();
    dropZone.hidden = true;
    uploadAll([...event.dataTransfer.files]);
  });
}

async function uploadAll(files) {
  if (files.length === 0 || uploading) return;
  uploading = true;

  const labels = [...buttons].map((button) => button.querySelector("span"));
  const texts = labels.map((label) => label.textContent);
  const errors = [];
  for (const [index, file] of files.entries()) {
    for (const label of labels) label.textContent = `Wysyłam ${index + 1} z ${files.length}`;
    try {
      await uploadPhoto(file);
    } catch (error) {
      errors.push(`${file.name}: ${error.message}`);
    }
  }
  labels.forEach((label, index) => { label.textContent = texts[index]; });
  uploading = false;

  await refresh();
  showToast(errors.length > 0 ? errors.join("\n") : "Dodano.");
}
