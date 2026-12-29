import { createNewLink, deletePhoto, getLink, saveSettings } from "../api.js";
import { currentState, run } from "../state.js";
import { showToast } from "../toast.js";

const nameInput = document.querySelector("#set-name");
const copyLinkButton = document.querySelector("#copy-link");
const newLinkButton = document.querySelector("#new-link");
const photosInfo = document.querySelector("#photos-info");
const deleteAllButton = document.querySelector("#delete-all");

nameInput.addEventListener("change", () => {
  run(() => saveSettings({ name: nameInput.value }), "Zapisano.");
});
copyLinkButton.addEventListener("click", copyLink);
newLinkButton.addEventListener("click", () => {
  if (confirm("Stary link przestanie działać na wszystkich urządzeniach. Utworzyć nowy?")) {
    run(openNewLink, "Utworzono nowy link.");
  }
});
deleteAllButton.addEventListener("click", deleteAll);

export function renderSettings(state) {
  // nie zmienia pola, w którym ktoś właśnie pisze
  if (document.activeElement !== nameInput) nameInput.value = state.frame.name;
  photosInfo.textContent = "Dodane zdjęcia: " + state.photos.length;
  deleteAllButton.disabled = state.photos.length === 0;
}

// link daje serwer, bo adres localhost nie działa na telefonie
async function copyLink() {
  let link;
  try {
    link = await getLink();
  } catch (error) {
    showToast(error.message);
    return;
  }

  try {
    await navigator.clipboard.writeText(link);
    showToast("Skopiowano link.");
  } catch {
    // bez https przeglądarka może nie pozwolić, wtedy kopiuje się ręcznie
    prompt("Skopiuj ten link:", link);
  }
}

// przechodzi na nowy adres, bo stary już nie działa
async function openNewLink() {
  const key = await createNewLink();
  location.replace(`../${key}/#settings`);
}

function deleteAll() {
  const photos = currentState().photos;
  if (!confirm(`Usunąć wszystkie zdjęcia (${photos.length})? Tego nie da się cofnąć.`)) return;
  run(async () => {
    for (const photo of photos) await deletePhoto(photo.id);
  }, "Usunięto wszystkie zdjęcia.");
}
