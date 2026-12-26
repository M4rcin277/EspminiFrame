import { uploadPhoto } from "./api.js";
import { refresh } from "./state.js";
import { showToast } from "./toast.js";

const inputs = document.querySelectorAll(".upload input");
const dropZone = document.querySelector("#drop-zone");
const uploadInfo = document.querySelector("#upload-info");
let uploading = false;

export function setUpUpload() {
  for (const input of inputs) {
    input.addEventListener("change", uploadChosen);
  }
  document.addEventListener("dragstart", (event) => event.preventDefault());
  document.addEventListener("dragover", showDropZone);
  document.addEventListener("dragleave", hideDropZone);
  document.addEventListener("drop", uploadDropped);
}

async function uploadChosen(event) {
  const input = event.target;
  await uploadAll(Array.from(input.files));
  input.value = ""; // można wybrać ten sam plik jeszcze raz
}

function showDropZone(event) {
  event.preventDefault();
  dropZone.hidden = false;
}

function hideDropZone(event) {
  // brak relatedTarget = kursor opuścił okno
  if (!event.relatedTarget) dropZone.hidden = true;
}

function uploadDropped(event) {
  event.preventDefault();
  dropZone.hidden = true;
  uploadAll(Array.from(event.dataTransfer.files));
}

// wysyła zdjęcia po kolei i na końcu pokazuje błędy
async function uploadAll(files) {
  if (files.length === 0 || uploading) return;

  uploading = true;
  uploadInfo.hidden = false;
  const errors = [];
  let number = 1;
  for (const file of files) {
    uploadInfo.textContent = `Wysyłam zdjęcie ${number} z ${files.length}`;
    try {
      await uploadPhoto(file);
    } catch (error) {
      errors.push(`${file.name}: ${error.message}`);
    }
    number += 1;
  }
  uploading = false;
  uploadInfo.hidden = true;

  await refresh();
  if (errors.length > 0) showToast(errors.join("\n"));
  else showToast("Dodano.");
}
