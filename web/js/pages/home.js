import { controlShow, previewUrl, showPhoto } from "../api.js";
import { describeContact, setImage, setPressed } from "../helpers.js";
import { currentState, run } from "../state.js";
import { renderProgress } from "./progress.js";

const FILM_LENGTH = 20;
const INTERVALS = { 10: "co 10 sekund", 30: "co 30 sekund", 60: "co minutę", 300: "co 5 minut" };

const emptyText = document.querySelector("#view-home .empty");
const stage = document.querySelector("#stage");
const image = document.querySelector("#now-image");
const label = document.querySelector("#now-label");
const title = document.querySelector("#now-name");
const film = document.querySelector("#film");
const prevButton = document.querySelector("#prev");
const playButton = document.querySelector("#play");
const nextButton = document.querySelector("#next");
const playIcon = document.querySelector("#play use");
const playText = document.querySelector("#play span");
const onButton = document.querySelector("#show-on");
const offButton = document.querySelector("#show-off");
const showInfo = document.querySelector("#show-info");
const showCount = document.querySelector("#show-count");
const contact = document.querySelector("#home-contact");
let drawnFilm = "";

prevButton.addEventListener("click", () => {
  run(() => controlShow("prev"), "Ramka zmieni zdjęcie za chwilę.");
});
nextButton.addEventListener("click", () => {
  run(() => controlShow("next"), "Ramka zmieni zdjęcie za chwilę.");
});
playButton.addEventListener("click", () => {
  if (currentState().frame.playing) stopShow();
  else startShow();
});
onButton.addEventListener("click", startShow);
offButton.addEventListener("click", stopShow);

function startShow() {
  run(() => controlShow("play"), "Pokaz włączony.");
}

function stopShow() {
  run(() => controlShow("pause"), "Pokaz zatrzymany.");
}

export function renderHome(state) {
  const frame = state.frame;
  const photos = state.photos;

  renderShowCard(frame, photos);
  emptyText.hidden = photos.length > 0;
  stage.hidden = photos.length === 0;
  if (photos.length > 0) {
    renderCurrentPhoto(frame, photos);
    renderControls(frame);
    renderFilm(frame, photos.slice(0, FILM_LENGTH));
  }
}

// zdjęcie, które jest teraz na ramce
function renderCurrentPhoto(frame, photos) {
  let shown = photos.find((photo) => photo.id === frame.current_photo_id);
  if (!shown) {
    shown = photos[0];
    label.textContent = "Najnowsze zdjęcie";
  } else if (frame.online) {
    label.textContent = "Teraz na ekranie";
  } else {
    label.textContent = "Ostatnio na ekranie";
  }

  setImage(image, previewUrl(shown));
  image.alt = shown.name;
  title.textContent = shown.name;
  renderProgress(frame);
}

function renderControls(frame) {
  prevButton.disabled = !frame.online;
  playButton.disabled = !frame.online;
  nextButton.disabled = !frame.online;
  if (frame.playing) {
    playIcon.setAttribute("href", "#i-pause");
    playText.textContent = "Pauza";
  } else {
    playIcon.setAttribute("href", "#i-play");
    playText.textContent = "Start";
  }
}

function renderShowCard(frame, photos) {
  setPressed(onButton, frame.playing);
  setPressed(offButton, !frame.playing);
  if (frame.playing) showInfo.textContent = "Włączony, " + INTERVALS[frame.interval_s];
  else showInfo.textContent = "Zatrzymany";

  const inShow = photos.filter((photo) => photo.in_show);
  showCount.textContent = `${inShow.length} z ${photos.length}`;
  contact.textContent = describeContact(frame);
}

// pasek z miniaturami pod zdjęciem
function renderFilm(frame, photos) {
  const data = JSON.stringify(photos);
  if (data !== drawnFilm) {
    drawnFilm = data;
    film.replaceChildren();
    for (const photo of photos) film.append(createThumbnail(photo));
    film.append(createGalleryLink());
  }

  for (const button of film.querySelectorAll("button")) {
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
  return button;
}

function createGalleryLink() {
  const link = document.createElement("a");
  link.href = "#gallery";
  link.textContent = "Wszystkie";
  return link;
}
