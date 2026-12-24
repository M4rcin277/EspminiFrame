import { deletePhoto, previewUrl } from "../api.js";
import { showToast } from "../toast.js";

const dialog = document.querySelector("#photo");
const title = document.querySelector("#photo-name");
const image = document.querySelector("#photo-image");
const closeButton = document.querySelector("#photo-close");
const deleteButton = document.querySelector("#photo-delete");

closeButton.addEventListener("click", () => dialog.close());

export function openPhoto(photo, onDeleted) {
  title.textContent = photo.name;
  image.src = previewUrl(photo.id);
  deleteButton.onclick = () => removePhoto(photo, onDeleted);
  dialog.showModal();
}

async function removePhoto(photo, onDeleted) {
  if (!confirm(`Usunąć zdjęcie „${photo.name}”? Tego nie da się cofnąć.`)) return;

  dialog.close();
  try {
    await deletePhoto(photo.id);
    showToast("Usunięto.");
  } catch (error) {
    showToast(error.message);
  }
  await onDeleted();
}
