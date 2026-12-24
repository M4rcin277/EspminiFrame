import { createNewLink, saveSettings } from "../api.js";
import { run } from "../state.js";

const nameInput = document.querySelector("#set-name");
const orderButtons = document.querySelectorAll("#set-order button");
const intervalSelect = document.querySelector("#set-interval");
const lastSeen = document.querySelector("#last-seen");

const save = (changes) => run(() => saveSettings(changes), "Zapisano.");

nameInput.addEventListener("change", () => save({ name: nameInput.value }));
intervalSelect.addEventListener("change", () => save({ interval_s: Number(intervalSelect.value) }));
for (const button of orderButtons) {
  button.addEventListener("click", () => save({ order_mode: button.value }));
}

document.querySelector("#new-link").addEventListener("click", () => {
  if (!confirm("Stary link przestanie działać na wszystkich urządzeniach. Utworzyć nowy?")) return;
  run(async () => {
    const key = await createNewLink();
    location.replace(`../${key}/#settings`);
  });
});

export function renderSettings({ frame }) {
  if (document.activeElement !== nameInput) nameInput.value = frame.name;
  if (document.activeElement !== intervalSelect) intervalSelect.value = frame.interval_s;
  for (const button of orderButtons) {
    button.setAttribute("aria-pressed", button.value === frame.order_mode);
  }
  lastSeen.textContent = describeContact(frame);
}

function describeContact(frame) {
  if (frame.online) return "Teraz";
  if (!frame.last_seen) return "Jeszcze nie było";
  return new Date(frame.last_seen).toLocaleString("pl-PL", { dateStyle: "short", timeStyle: "short" });
}
