const VISIBLE_MS = 5000;
const element = document.querySelector("#toast");
let timer;

export function showToast(message) {
  element.textContent = message;
  element.classList.add("visible");
  clearTimeout(timer);
  timer = setTimeout(hideToast, VISIBLE_MS);
}

function hideToast() {
  element.classList.remove("visible");
}
