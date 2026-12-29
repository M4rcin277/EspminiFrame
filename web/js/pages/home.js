import { changePhoto, controlShow, previewUrl, saveSettings, showPhoto } from "../api.js";
import { setImage, setPressed } from "../helpers.js";
import { currentState, reconnect, run } from "../state.js";

const FILM_LENGTH = 20;

const empty = document.querySelector("#home-empty");
const image = document.querySelector("#now-image");
const now = document.querySelector("#now");
const label = document.querySelector("#now-label");
const title = document.querySelector("#now-name");
const skipButton = document.querySelector("#skip");
const prevButton = document.querySelector("#prev");
const nextButton = document.querySelector("#next");
const film = document.querySelector("#film");
const filmPhotos = document.querySelector("#film-photos");
const onButton = document.querySelector("#show-on");
const offButton = document.querySelector("#show-off");
const showInfo = document.querySelector("#show-info");
const intervalButtons = document.querySelectorAll("#interval button");
const brightness = document.querySelector("#brightness");
const brightnessText = document.querySelector("#brightness-text");
const reconnectButton = document.querySelector("#reconnect");
let drawnFilm = "";

skipButton.addEventListener("click", skipOrRestore);
prevButton.addEventListener("click", () => {
  run(() => controlShow("prev"), "Ramka zmieni zdjęcie za chwilę.");
});
nextButton.addEventListener("click", () => {
  run(() => controlShow("next"), "Ramka zmieni zdjęcie za chwilę.");
});
onButton.addEventListener("click", () => {
  run(() => controlShow("play"), "Pokaz włączony.");
});
offButton.addEventListener("click", () => {
  run(() => controlShow("pause"), "Pokaz zatrzymany.");
});
for (const button of intervalButtons) {
  button.addEventListener("click", () => {
    run(() => saveSettings({ interval_s: Number(button.value) }), "Zapisano.");
  });
}
// w trakcie przesuwania zmienia się tylko napis, zapis jest po puszczeniu suwaka
brightness.addEventListener("input", showBrightness);
brightness.addEventListener("change", () => {
  run(() => saveSettings({ brightness: Number(brightness.value) }), "Zapisano.");
});
reconnectButton.addEventListener("click", reconnect);

export function renderHome(state) {
  const photos = state.photos;
  const isEmpty = photos.length === 0;

  empty.hidden = !isEmpty;
  image.hidden = isEmpty;
  now.hidden = isEmpty;
  film.hidden = isEmpty;
  renderSide(state.frame, photos);
  if (!isEmpty) {
    renderCurrentPhoto(state);
    renderFilm(state.frame, photos.slice(0, FILM_LENGTH));
  }
}

// zdjęcie z ramki, a gdy ramka nic nie pokazuje, to najnowsze
function findShown(state) {
  const shown = state.photos.find((photo) => photo.id === state.frame.current_photo_id);
  return shown || state.photos[0];
}

function renderCurrentPhoto(state) {
  const frame = state.frame;
  const shown = findShown(state);

  if (shown.id !== frame.current_photo_id) label.textContent = "Najnowsze zdjęcie";
  else if (frame.online) label.textContent = "Teraz na ramce";
  else label.textContent = "Ostatnio na ramce";

  setImage(image, previewUrl(shown));
  image.alt = shown.name;
  title.textContent = shown.name;
  skipButton.textContent = shown.in_show ? "Pomiń" : "Przywróć";

  // przy jednym zdjęciu nie ma na co zmieniać
  const canChange = frame.online && state.photos.length > 1;
  prevButton.disabled = !canChange;
  nextButton.disabled = !canChange;
}

function skipOrRestore() {
  const state = currentState();
  const photo = findShown(state);
  if (!photo.in_show) {
    run(() => changePhoto(photo.id, { in_show: true }), "Zdjęcie wróciło do pokazu.");
    return;
  }
  run(async () => {
    // najpierw następne, bo ramka pokazuje jeszcze to pomijane
    if (state.frame.online) await controlShow("next");
    await changePhoto(photo.id, { in_show: false });
  }, "Pominięto.");
}

function renderSide(frame, photos) {
  setPressed(onButton, frame.playing);
  setPressed(offButton, !frame.playing);

  const inShow = photos.filter((photo) => photo.in_show);
  if (!frame.playing) showInfo.textContent = "Zatrzymany.";
  else if (photos.length === 0) showInfo.textContent = "Włączony. Ruszy, gdy dodasz zdjęcia.";
  else if (photos.length === 1) showInfo.textContent = `W pokazie ${inShow.length} z 1 zdjęcia.`;
  else showInfo.textContent = `W pokazie ${inShow.length} z ${photos.length} zdjęć.`;

  for (const button of intervalButtons) {
    setPressed(button, Number(button.value) === frame.interval_s);
  }

  // nie rusza suwaka, który ktoś właśnie przesuwa
  if (!brightness.matches(":active")) {
    brightness.value = frame.brightness;
    showBrightness();
  }
}

function showBrightness() {
  brightnessText.textContent = brightness.value + "%";
}

// pasek z miniaturami pod zdjęciem
function renderFilm(frame, photos) {
  const data = JSON.stringify(photos);
  if (data !== drawnFilm) {
    drawnFilm = data;
    filmPhotos.replaceChildren();
    for (const photo of photos) filmPhotos.append(createThumbnail(photo));
  }

  for (const button of filmPhotos.querySelectorAll("button")) {
    button.disabled = !frame.online;
    setPressed(button, Number(button.value) === frame.current_photo_id);
  }
}

function createThumbnail(photo) {
  const small = document.createElement("img");
  small.src = previewUrl(photo);
  small.alt = photo.name;

  const button = document.createElement("button");
  button.type = "button";
  button.value = photo.id;
  button.append(small);
  button.addEventListener("click", () => {
    run(() => showPhoto(photo.id), "Ramka pokaże to zdjęcie za chwilę.");
  });

  if (!photo.in_show) {
    const badge = document.createElement("span");
    badge.className = "badge";
    badge.textContent = "Pominięte";
    button.append(badge);
  }
  return button;
}
