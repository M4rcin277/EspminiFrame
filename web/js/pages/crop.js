import { changePhoto, tryCropUrl } from "../api.js";
import { run } from "../state.js";

const PREVIEW_DELAY_MS = 150;

const form = document.querySelector("#crop");
const modeButtons = document.querySelectorAll("#crop-mode button");
const sliders = document.querySelector("#crop-sliders");
let edited = null;
let timer;

export function isCropping() {
  return edited !== null;
}

export function openCrop(photo, image, onClose) {
  edited = { photo, image, crop: { ...photo.crop }, onClose };
  for (const name of ["zoom", "x", "y"]) form.elements[name].value = photo.crop[name];
  form.hidden = false;
  showDraft();
}

export function closeCrop() {
  clearTimeout(timer);
  edited = null;
  form.hidden = true;
}

function showDraft() {
  const { photo, image, crop } = edited;
  for (const button of modeButtons) {
    button.setAttribute("aria-pressed", button.value === crop.mode);
  }
  sliders.hidden = crop.mode === "whole";

  clearTimeout(timer);
  timer = setTimeout(() => {
    image.src = tryCropUrl(photo, crop);
  }, PREVIEW_DELAY_MS);
}

function finish() {
  const { onClose } = edited;
  closeCrop();
  onClose();
}

for (const button of modeButtons) {
  button.addEventListener("click", () => {
    edited.crop.mode = button.value;
    showDraft();
  });
}

sliders.addEventListener("input", ({ target }) => {
  edited.crop[target.name] = Number(target.value);
  showDraft();
});

document.querySelector("#crop-cancel").addEventListener("click", finish);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const { photo, crop } = edited;
  await run(() => changePhoto(photo.id, { crop }), "Zapisano.");
  if (edited?.photo === photo) finish();
});
