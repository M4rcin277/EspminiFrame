// wysyła zapytanie do serwera, a przy błędzie rzuca komunikat
async function request(path, options) {
  let response;
  try {
    response = await fetch("api/" + path, options);
  } catch {
    throw new Error("Brak połączenia z serwerem.");
  }
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return response;
}

async function readErrorMessage(response) {
  try {
    const body = await response.json();
    if (body.message) return body.message;
  } catch {
    // odpowiedź nie jest w formacie JSON
  }
  return "Serwer zgłosił błąd. Szczegóły są w jego oknie.";
}

function sendJson(method, path, data) {
  return request(path, {
    method: method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function getState() {
  const response = await request("state");
  return response.json();
}

// po zmianie kadru zmienia się wersja, więc przeglądarka pobiera nowy obraz
export function previewUrl(photo) {
  return `api/photos/${photo.id}/preview?v=${photo.version}`;
}

export function tryCropUrl(photo, crop) {
  return `api/photos/${photo.id}/try-crop?mode=${crop.mode}&x=${crop.x}&y=${crop.y}&zoom=${crop.zoom}`;
}

export function uploadPhoto(file) {
  const form = new FormData();
  form.append("file", file);
  return request("photos", { method: "POST", body: form });
}

export function deletePhoto(id) {
  return request(`photos/${id}`, { method: "DELETE" });
}

// changes, np. { in_show: true }
export function changePhoto(id, changes) {
  return sendJson("PATCH", `photos/${id}`, changes);
}

export function saveSettings(changes) {
  return sendJson("PATCH", "settings", changes);
}

export async function getLink() {
  const response = await request("link");
  const body = await response.json();
  return body.link;
}

export async function createNewLink() {
  const response = await sendJson("POST", "new-link", {});
  const body = await response.json();
  return body.key;
}

// action: "next", "prev", "play" albo "pause"
export function controlShow(action) {
  return sendJson("POST", "show", { action: action });
}

export function showPhoto(id) {
  return sendJson("POST", "show", { action: "photo", id: id });
}
