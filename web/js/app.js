import { renderGallery } from "./pages/gallery.js";
import { renderHome } from "./pages/home.js";
import { renderPhoto } from "./pages/photo.js";
import { renderSettings } from "./pages/settings.js";
import { currentState, startRefreshing } from "./state.js";
import { setUpUpload } from "./upload.js";

const VIEWS = {
  home: renderHome,
  gallery: renderGallery,
  photo: renderPhoto,
  settings: renderSettings,
};
const DEFAULT_VIEW = "home";

const frameName = document.querySelector("#frame-name");
const frameStatus = document.querySelector("#frame-status");
const offlineNote = document.querySelector("#offline-note");

function render() {
  const state = currentState();
  if (!state) return;

  const [name, id] = location.hash.slice(1).split("-");
  const viewName = name in VIEWS ? name : DEFAULT_VIEW;

  const tabName = viewName === "photo" ? "gallery" : viewName;

  for (const section of document.querySelectorAll("main > section")) {
    section.hidden = section.id !== `view-${viewName}`;
  }
  for (const link of document.querySelectorAll(".tabs a")) {
    if (link.hash === `#${tabName}`) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }

  const { frame } = state;
  document.title = frame.name;
  frameName.textContent = frame.name;
  frameStatus.textContent = frame.online ? "Połączona" : "Wyłączona";
  frameStatus.classList.toggle("online", frame.online);
  offlineNote.hidden = frame.online;

  VIEWS[viewName](state, Number(id));
}

document.querySelectorAll(".upload").forEach(setUpUpload);
window.addEventListener("hashchange", () => {
  render();
  scrollTo(0, 0);
});
startRefreshing(render);
