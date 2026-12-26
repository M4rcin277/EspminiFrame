import { changePhoto, deletePhoto, previewUrl, showPhoto } from "../api.js";
import { setImage, setPressed } from "../helpers.js";
import { currentState, run } from "../state.js";
import { closeCrop, isCropping, openCrop } from "./crop.js";

const title = document.querySelector("#photo-name");
const image = document.querySelector("#photo-image");
const actions = document.querySelector("#photo-actions");
const showButton = document.querySelector("#photo-show");
const prevButton = document.querySelector("#photo-prev");
const nextButton = document.querySelector("#photo-next");
const yesButton = document.querySelector("#in-show-yes");
const noButton = document.querySelector("#in-show-no");
const cropButton = document.querySelector("#photo-crop");
const deleteButton = document.querySelector("#photo-delete");
let photo = null;

showButton.addEventListener("click", () => {
  run(() => showPhoto(photo.id), "Ramka pokaże to zdjęcie za chwilę.");
});
yesButton.addEventListener("click", () => {
  run(() => changePhoto(photo.id, { in_show: true }), "Zapisano.");
});
noButton.addEventListener("click", () => {
  run(() => changePhoto(photo.id, { in_show: false }), "Zapisano.");
});
prevButton.addEventListener("click", () => openNeighbour(-1));
nextButton.addEventListener("click", () => openNeighbour(1));
cropButton.addEventListener("click", () => {
  actions.hidden = true;
  openCrop(photo, image, finishCrop);
});
deleteButton.addEventListener("click", () => {
  if (confirm(`Usunąć zdjęcie „${photo.name}”? Tego nie da się cofnąć.`)) {
    run(() => deletePhoto(photo.id), "Usunięto.");
  }
});

function openNeighbour(step) {
  const photos = currentState().photos;
  const index = findIndex(photos, photo.id) + step;
  if (photos[index]) location.hash = "photo-" + photos[index].id;
}

function findIndex(photos, id) {
  return photos.findIndex((item) => item.id === id);
}

function finishCrop() {
  renderPhoto(currentState(), photo.id);
}

// przy kadrowaniu nie odświeża, żeby nie zgubić zmian
export function renderPhoto(state, id) {
  if (isCropping() && photo.id === id) return;
  closeCrop();

  const index = findIndex(state.photos, id);
  if (index === -1) {
    location.hash = "gallery";
    return;
  }
  photo = state.photos[index];

  title.textContent = photo.name;
  image.alt = photo.name;
  setImage(image, previewUrl(photo));
  actions.hidden = false;
  showButton.disabled = !state.frame.online;
  prevButton.disabled = index === 0;
  nextButton.disabled = index === state.photos.length - 1;
  setPressed(yesButton, photo.in_show);
  setPressed(noButton, !photo.in_show);
}
