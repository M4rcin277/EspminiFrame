import { getPhotos, previewUrl, uploadPhoto } from "../api.js";
import { showToast } from "../toast.js";
import { openPhoto } from "./photo.js";

const grid = document.querySelector("#photos");
const emptyText = document.querySelector("#empty");
const fileInput = document.querySelector("#files");
const addLabel = document.querySelector("#add span");

fileInput.addEventListener("change", uploadSelected);

export async function refreshGallery() {
  try {
    const photos = await getPhotos();
    grid.replaceChildren(...photos.map(createTile));
    emptyText.hidden = photos.length > 0;
  } catch (error) {
    showToast(error.message);
  }
}

async function uploadSelected() {
  const files = [...fileInput.files];
  if (files.length === 0) return;

  const buttonText = addLabel.textContent;
  const errors = [];
  fileInput.disabled = true;

  for (const [index, file] of files.entries()) {
    addLabel.textContent = `Wysyłam ${index + 1} z ${files.length}…`;
    try {
      await uploadPhoto(file);
    } catch (error) {
      errors.push(`${file.name}: ${error.message}`);
    }
  }

  addLabel.textContent = buttonText;
  fileInput.disabled = false;
  fileInput.value = "";
  await refreshGallery();
  showToast(errors.length > 0 ? errors.join("\n") : "Dodano.");
}

function createTile(photo) {
  const image = document.createElement("img");
  image.src = previewUrl(photo.id);
  image.alt = photo.name;
  image.loading = "lazy";

  const button = document.createElement("button");
  button.type = "button";
  button.append(image);
  button.addEventListener("click", () => openPhoto(photo, refreshGallery));

  const tile = document.createElement("li");
  tile.append(button);
  return tile;
}
