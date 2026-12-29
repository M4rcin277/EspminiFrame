import { getState } from "./api.js";
import { showToast } from "./toast.js";

const REFRESH_MS = 3000;
// ostatnie dane z serwera, korzystają z nich wszystkie widoki
let state = null;
let lastError = "";
let onChange = null;

export function currentState() {
  return state;
}

// co 3 sekundy pobiera dane i odświeża widok
export function startRefreshing(render) {
  onChange = render;
  refresh();
  setInterval(refreshIfVisible, REFRESH_MS);
}

function refreshIfVisible() {
  if (!document.hidden) refresh();
}

export async function refresh() {
  try {
    state = await getState();
    lastError = "";
    onChange();
  } catch (error) {
    // ten sam błąd pokazuje tylko raz
    if (error.message !== lastError) showToast(error.message);
    lastError = error.message;
  }
}

// wykonuje akcję, pokazuje komunikat i odświeża dane
export async function run(action, message) {
  try {
    await action();
    showToast(message);
  } catch (error) {
    showToast(error.message);
  }
  await refresh();
}

// ramka sama łączy się z serwerem, tu tylko sprawdzamy, czy się odzywa
export async function reconnect() {
  await refresh();
  if (lastError !== "") showToast(lastError);
  else if (state.frame.online) showToast("Ramka jest podłączona.");
  else showToast("Ramka się nie odzywa. Sprawdź jej zasilanie i Wi-Fi.");
}
