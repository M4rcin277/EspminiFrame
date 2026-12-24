import { getState } from "./api.js";
import { showToast } from "./toast.js";

const REFRESH_MS = 3000;
let state = null;
let lastError = "";
let listener = () => {};

export function currentState() {
  return state;
}

export function startRefreshing(onChange) {
  listener = onChange;
  refresh();
  setInterval(() => {
    if (!document.hidden) refresh();
  }, REFRESH_MS);
}

export async function refresh() {
  try {
    state = await getState();
    lastError = "";
    listener(state);
  } catch (error) {
    if (error.message !== lastError) showToast(error.message);
    lastError = error.message;
  }
}

export async function run(action, message = "") {
  try {
    await action();
    if (message) showToast(message);
  } catch (error) {
    showToast(error.message);
  }
  await refresh();
}
