import { changePhoto, controlShow, deletePhoto, previewUrl } from "../api.js";
import { currentState, run } from "../state.js";
import { closeCrop, isCropping, openCrop } from "./crop.js";

const title = document.querySelector("#photo-name");
const image = document.querySelector("#photo-image");
const actions = document.querySelector("#photo-actions");
const showButton = document.querySelector("#photo-show");
const steps = document.querySelector("#photo-steps");
const inShowButtons = document.querySelectorAll("#photo-in-show button");
let photo = null;

showButton.addEventListener("click", () => {
  run(() => controlShow("photo", photo.id), "Ramka pokaże to zdjęcie za chwilę.");
});

for (const button of inShowButtons) {
  button.addEventListener("click", () => {
    run(() => changePhoto(photo.id, { in_show: button.value === "yes" }), "Zapisano.");
  });
}

steps.addEventListener("click", ({ target }) => {
  const { photos } = currentState();
  const index = photos.findIndex((item) => item.id === photo.id) + Number(target.value);
  if (photos[index]) location.hash = `photo-${photos[index].id}`;
});

document.querySelector("#photo-crop").addEventListener("click", () => {
  actions.hidden = true;
  openCrop(photo, image, () => renderPhoto(currentState(), photo.id));
});

document.querySelector("#photo-delete").addEventListener("click", () => {
  if (!confirm(`Usunąć zdjęcie „${photo.name}”? Tego nie da się cofnąć.`)) return;
  run(() => deletePhoto(photo.id), "Usunięto.");
});

export function renderPhoto({ frame, photos }, id) {
  if (isCropping() && photo.id === id) return;
  closeCrop();

  const index = photos.findIndex((item) => item.id === id);
  if (index === -1) {
    location.hash = "gallery";
    return;
  }
  photo = photos[index];

  title.textContent = photo.name;
  image.alt = photo.name;
  if (image.getAttribute("src") !== previewUrl(photo)) image.src = previewUrl(photo);
  actions.hidden = false;
  showButton.disabled = !frame.online;
  steps.children[0].disabled = index === 0;
  steps.children[1].disabled = index === photos.length - 1;
  for (const button of inShowButtons) {
    button.setAttribute("aria-pressed", (button.value === "yes") === photo.in_show);
  }
}
