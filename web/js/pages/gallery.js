import { changePhoto, deletePhoto, previewUrl } from "../api.js";
import { currentState, run } from "../state.js";

const view = document.querySelector("#view-gallery");
const grid = document.querySelector("#photos");
const count = document.querySelector("#photo-count");
const galleryBar = document.querySelector("#gallery-bar");
const selectBar = document.querySelector("#select-bar");
const startButton = document.querySelector("#select-start");
const allButton = document.querySelector("#select-all");
const endButton = document.querySelector("#select-end");
const selectActions = document.querySelector("#select-actions");

let selecting = false;
const selected = new Set();
let drawn = "";

startButton.addEventListener("click", () => setSelecting(true));
endButton.addEventListener("click", () => setSelecting(false));
allButton.addEventListener("click", () => {
  for (const photo of currentState().photos) selected.add(photo.id);
  renderGallery(currentState());
});
selectActions.addEventListener("click", ({ target }) => changeSelected(target.value));

export function renderGallery({ photos, frame }) {
  const existing = new Set(photos.map((photo) => photo.id));
  for (const id of selected) if (!existing.has(id)) selected.delete(id);

  galleryBar.hidden = selecting;
  startButton.disabled = photos.length === 0;
  selectBar.hidden = !selecting;
  selectActions.hidden = !selecting;
  for (const button of selectActions.children) button.disabled = selected.size === 0;
  count.textContent = selecting ? `(wybrane: ${selected.size})` : `(${photos.length})`;
  view.querySelector(".empty").hidden = photos.length > 0;

  const data = JSON.stringify([photos, frame.current_photo_id]);
  if (data !== drawn) {
    drawn = data;
    grid.replaceChildren(...photos.map((photo) => createTile(photo, frame)));
  }
  for (const button of grid.querySelectorAll("button")) {
    if (selecting) button.setAttribute("aria-pressed", selected.has(Number(button.value)));
    else button.removeAttribute("aria-pressed");
  }
}

function setSelecting(value) {
  selecting = value;
  selected.clear();
  renderGallery(currentState());
}

function openOrSelect(id) {
  if (!selecting) {
    location.hash = `photo-${id}`;
    return;
  }
  if (!selected.delete(id)) selected.add(id);
  renderGallery(currentState());
}

async function changeSelected(action) {
  if (!action) return;
  const ids = [...selected];
  if (action === "delete" && !confirm(`Usunąć zdjęcia (${ids.length})? Tego nie da się cofnąć.`)) return;

  await run(async () => {
    for (const id of ids) {
      if (action === "delete") await deletePhoto(id);
      else await changePhoto(id, { in_show: action === "in" });
    }
  }, action === "delete" ? "Usunięto." : "Zapisano.");
  setSelecting(false);
}

function createTile(photo, frame) {
  const image = document.createElement("img");
  image.src = previewUrl(photo);
  image.alt = photo.name;
  image.loading = "lazy";

  const button = document.createElement("button");
  button.type = "button";
  button.value = photo.id;
  button.classList.toggle("current", photo.id === frame.current_photo_id);
  button.append(image);
  button.addEventListener("click", () => openOrSelect(photo.id));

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
