import { changePhoto, deletePhoto, previewUrl } from "../api.js";
import { setPressed } from "../helpers.js";
import { currentState, run } from "../state.js";

const emptyText = document.querySelector("#view-gallery .empty");
const grid = document.querySelector("#photos");
const count = document.querySelector("#photo-count");
const galleryBar = document.querySelector("#gallery-bar");
const selectBar = document.querySelector("#select-bar");
const selectActions = document.querySelector("#select-actions");
const startButton = document.querySelector("#select-start");
const allButton = document.querySelector("#select-all");
const endButton = document.querySelector("#select-end");
const inButton = document.querySelector("#select-in");
const outButton = document.querySelector("#select-out");
const deleteButton = document.querySelector("#select-delete");

let selecting = false;
let selected = [];
let drawn = "";

startButton.addEventListener("click", startSelecting);
endButton.addEventListener("click", stopSelecting);
allButton.addEventListener("click", selectAll);
inButton.addEventListener("click", () => putInShow(true));
outButton.addEventListener("click", () => putInShow(false));
deleteButton.addEventListener("click", deleteSelected);

export function renderGallery(state) {
  const photos = state.photos;
  removeMissing(photos);

  emptyText.hidden = photos.length > 0;
  startButton.disabled = photos.length === 0;
  galleryBar.hidden = selecting;
  selectBar.hidden = !selecting;
  selectActions.hidden = !selecting;
  inButton.disabled = selected.length === 0;
  outButton.disabled = selected.length === 0;
  deleteButton.disabled = selected.length === 0;
  if (selecting) count.textContent = `(wybrane: ${selected.length})`;
  else count.textContent = `(${photos.length})`;

  drawTiles(photos, state.frame.current_photo_id);
  markSelected();
}

// odznacza zdjęcia, których już nie ma
function removeMissing(photos) {
  const ids = photos.map((photo) => photo.id);
  selected = selected.filter((id) => ids.includes(id));
}

// rysuje siatkę tylko wtedy, gdy coś się zmieniło
function drawTiles(photos, currentId) {
  const data = JSON.stringify([photos, currentId]);
  if (data === drawn) return;
  drawn = data;

  grid.replaceChildren();
  for (const photo of photos) {
    grid.append(createTile(photo, photo.id === currentId));
  }
}

function markSelected() {
  for (const button of grid.querySelectorAll("button")) {
    if (selecting) setPressed(button, selected.includes(Number(button.value)));
    else button.removeAttribute("aria-pressed");
  }
}

function createTile(photo, isCurrent) {
  const image = document.createElement("img");
  image.src = previewUrl(photo);
  image.alt = photo.name;
  image.loading = "lazy";

  const button = document.createElement("button");
  button.type = "button";
  button.value = photo.id;
  button.append(image);
  button.addEventListener("click", () => openOrSelect(photo.id));
  if (isCurrent) button.classList.add("current");

  if (!photo.in_show) {
    const badge = document.createElement("span");
    badge.className = "badge";
    badge.textContent = "Poza pokazem";
    button.append(badge);
  }

  const tile = document.createElement("li");
  tile.append(button);
  return tile;
}

// klik otwiera zdjęcie albo je zaznacza
function openOrSelect(id) {
  if (!selecting) {
    location.hash = "photo-" + id;
    return;
  }
  if (selected.includes(id)) selected = selected.filter((item) => item !== id);
  else selected.push(id);
  renderGallery(currentState());
}

function startSelecting() {
  selecting = true;
  renderGallery(currentState());
}

function stopSelecting() {
  selecting = false;
  selected = [];
  renderGallery(currentState());
}

function selectAll() {
  selected = currentState().photos.map((photo) => photo.id);
  renderGallery(currentState());
}

async function putInShow(value) {
  await run(async () => {
    for (const id of selected) await changePhoto(id, { in_show: value });
  }, "Zapisano.");
  stopSelecting();
}

async function deleteSelected() {
  if (!confirm(`Usunąć zdjęcia (${selected.length})? Tego nie da się cofnąć.`)) return;
  await run(async () => {
    for (const id of selected) await deletePhoto(id);
  }, "Usunięto.");
  stopSelecting();
}
