import { controlShow, previewUrl } from "../api.js";
import { currentState, run } from "../state.js";

const FILM_LENGTH = 20;
const INTERVALS = { 10: "co 10 sekund", 30: "co 30 sekund", 60: "co minutę", 300: "co 5 minut" };

const view = document.querySelector("#view-home");
const stage = document.querySelector("#stage");
const image = document.querySelector("#now-image");
const label = document.querySelector("#now-label");
const title = document.querySelector("#now-name");
const film = document.querySelector("#film");
const controls = document.querySelector("#controls");
const playButton = document.querySelector("#play");
const showInfo = document.querySelector("#show-info");
let drawnFilm = "";

controls.addEventListener("click", ({ target }) => {
  if (target.value) run(() => controlShow(target.value), "Ramka zmieni zdjęcie za chwilę.");
});

playButton.addEventListener("click", () => {
  run(() => controlShow(currentState().frame.playing ? "pause" : "play"));
});

export function renderHome({ frame, photos }) {
  view.querySelector(".empty").hidden = photos.length > 0;
  stage.hidden = photos.length === 0;
  playButton.textContent = frame.playing ? "Pauza" : "Start";
  showInfo.textContent = frame.playing ? `Włączony, ${INTERVALS[frame.interval_s]}` : "Zatrzymany";
  for (const button of controls.children) button.disabled = !frame.online;
  if (photos.length === 0) return;

  const current = photos.find((photo) => photo.id === frame.current_photo_id);
  const shown = current ?? photos[0];
  setSource(image, previewUrl(shown));
  image.alt = shown.name;
  title.textContent = shown.name;
  label.textContent = describe(current, frame);
  renderFilm(photos.slice(0, FILM_LENGTH), frame);
}

function describe(current, frame) {
  if (!current) return "Najnowsze zdjęcie";
  return frame.online ? "Teraz na ekranie" : "Ostatnio na ekranie";
}

function renderFilm(photos, frame) {
  const data = JSON.stringify(photos);
  if (data !== drawnFilm) {
    drawnFilm = data;
    film.replaceChildren(...photos.map(createFrame));
  }
  for (const button of film.children) {
    button.disabled = !frame.online;
    button.setAttribute("aria-pressed", Number(button.value) === frame.current_photo_id);
  }
}

function createFrame(photo) {
  const small = document.createElement("img");
  small.src = previewUrl(photo);
  small.alt = photo.name;

  const button = document.createElement("button");
  button.type = "button";
  button.value = photo.id;
  button.append(small);
  button.addEventListener("click", () => {
    run(() => controlShow("photo", photo.id), "Ramka pokaże to zdjęcie za chwilę.");
  });
  return button;
}

function setSource(element, source) {
  if (element.getAttribute("src") !== source) element.src = source;
}
