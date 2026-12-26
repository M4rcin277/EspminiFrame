import { changePhoto, tryCropUrl } from "../api.js";
import { setPressed } from "../helpers.js";
import { run } from "../state.js";

const PREVIEW_DELAY_MS = 150;

const form = document.querySelector("#crop");
const fillButton = document.querySelector("#crop-fill");
const wholeButton = document.querySelector("#crop-whole");
const cancelButton = document.querySelector("#crop-cancel");
const sliders = document.querySelector("#crop-sliders");
const zoomSlider = document.querySelector("#crop-zoom");
const xSlider = document.querySelector("#crop-x");
const ySlider = document.querySelector("#crop-y");

let photo = null;
let image = null;
let mode = "fill";
let onFinish = null;
let timer;

fillButton.addEventListener("click", () => changeMode("fill"));
wholeButton.addEventListener("click", () => changeMode("whole"));
sliders.addEventListener("input", showPreview);
cancelButton.addEventListener("click", finish);
form.addEventListener("submit", save);

export function isCropping() {
  return photo !== null;
}

// otwiera się z widoku zdjęcia, a po zakończeniu wywołuje callback
export function openCrop(chosenPhoto, photoImage, callback) {
  photo = chosenPhoto;
  image = photoImage;
  onFinish = callback;
  zoomSlider.value = photo.crop.zoom;
  xSlider.value = photo.crop.x;
  ySlider.value = photo.crop.y;
  form.hidden = false;
  changeMode(photo.crop.mode);
}

export function closeCrop() {
  clearTimeout(timer);
  photo = null;
  form.hidden = true;
}

function changeMode(newMode) {
  mode = newMode;
  setPressed(fillButton, mode === "fill");
  setPressed(wholeButton, mode === "whole");
  sliders.hidden = mode === "whole";
  showPreview();
}

// ustawienia kadru z suwaków
function readCrop() {
  return {
    mode: mode,
    x: Number(xSlider.value),
    y: Number(ySlider.value),
    zoom: Number(zoomSlider.value),
  };
}

function showPreview() {
  // pyta serwer dopiero, gdy suwak stanie
  clearTimeout(timer);
  timer = setTimeout(() => {
    image.src = tryCropUrl(photo, readCrop());
  }, PREVIEW_DELAY_MS);
}

async function save(event) {
  event.preventDefault();
  const savedPhoto = photo;
  const crop = readCrop();
  await run(() => changePhoto(savedPhoto.id, { crop: crop }), "Zapisano.");
  // w trakcie zapisu ekran mógł się zmienić
  if (photo === savedPhoto) finish();
}

function finish() {
  closeCrop();
  onFinish();
}
