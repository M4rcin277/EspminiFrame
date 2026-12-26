import { createNewLink, saveSettings } from "../api.js";
import { describeContact, setPressed } from "../helpers.js";
import { run } from "../state.js";

const nameInput = document.querySelector("#set-name");
const newestButton = document.querySelector("#order-newest");
const randomButton = document.querySelector("#order-random");
const intervalSelect = document.querySelector("#set-interval");
const lastSeen = document.querySelector("#last-seen");
const newLinkButton = document.querySelector("#new-link");

nameInput.addEventListener("change", () => save({ name: nameInput.value }));
newestButton.addEventListener("click", () => save({ order_mode: "newest" }));
randomButton.addEventListener("click", () => save({ order_mode: "random" }));
intervalSelect.addEventListener("change", () => {
  save({ interval_s: Number(intervalSelect.value) });
});
newLinkButton.addEventListener("click", () => {
  if (confirm("Stary link przestanie działać na wszystkich urządzeniach. Utworzyć nowy?")) {
    run(openNewLink, "Utworzono nowy link.");
  }
});

function save(changes) {
  run(() => saveSettings(changes), "Zapisano.");
}

// przechodzi na nowy adres, bo stary już nie działa
async function openNewLink() {
  const key = await createNewLink();
  location.replace(`../${key}/#settings`);
}

export function renderSettings(state) {
  const frame = state.frame;
  // nie zmienia pola, w którym ktoś właśnie pisze
  if (document.activeElement !== nameInput) nameInput.value = frame.name;
  if (document.activeElement !== intervalSelect) intervalSelect.value = frame.interval_s;
  setPressed(newestButton, frame.order_mode === "newest");
  setPressed(randomButton, frame.order_mode === "random");
  lastSeen.textContent = describeContact(frame);
}
