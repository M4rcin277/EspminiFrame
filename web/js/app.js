import { renderGallery } from "./pages/gallery.js";
import { renderHome } from "./pages/home.js";
import { renderPhoto } from "./pages/photo.js";
import { renderSettings } from "./pages/settings.js";
import { currentState, startRefreshing } from "./state.js";
import { setUpUpload } from "./upload.js";

const frameName = document.querySelector("#frame-name");
const frameStatus = document.querySelector("#frame-status");
const offlineNote = document.querySelector("#offline-note");
const sections = document.querySelectorAll("main > section");
const tabs = document.querySelectorAll(".tabs a");

// wybiera widok po adresie i rysuje go na nowo
function render() {
  const state = currentState();
  if (state === null) return;

  renderTop(state.frame);

  // adres kończy się np. na #settings albo #photo-7
  const hash = location.hash;
  if (hash === "#gallery") {
    openView("gallery", "gallery");
    renderGallery(state);
  } else if (hash.startsWith("#photo-")) {
    openView("photo", "gallery");
    renderPhoto(state, Number(hash.replace("#photo-", "")));
  } else if (hash === "#settings") {
    openView("settings", "settings");
    renderSettings(state);
  } else {
    openView("home", "home");
    renderHome(state);
  }
}

// pokazuje jeden widok i zaznacza jego zakładkę
function openView(viewName, tabName) {
  for (const section of sections) {
    section.hidden = section.id !== "view-" + viewName;
  }
  for (const tab of tabs) {
    if (tab.hash === "#" + tabName) tab.setAttribute("aria-current", "page");
    else tab.removeAttribute("aria-current");
  }
}

function renderTop(frame) {
  document.title = frame.name;
  frameName.textContent = frame.name;
  offlineNote.hidden = frame.online;
  if (frame.online) {
    frameStatus.textContent = "Podłączona";
    frameStatus.classList.add("online");
  } else {
    frameStatus.textContent = "Niepodłączona";
    frameStatus.classList.remove("online");
  }
}

function changeView() {
  render();
  scrollTo(0, 0);
}

window.addEventListener("hashchange", changeView);
setUpUpload();
startRefreshing(render);
