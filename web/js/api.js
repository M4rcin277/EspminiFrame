async function request(path, options) {
  let response;
  try {
    response = await fetch(`api/${path}`, options);
  } catch {
    throw new Error("Brak połączenia z serwerem.");
  }
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.message ?? "Serwer zgłosił błąd. Szczegóły są w jego oknie.");
  }
  return response;
}

function sendJson(method, path, data = {}) {
  return request(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function getState() {
  return (await request("state")).json();
}

export function previewUrl(photo) {
  return `api/photos/${photo.id}/preview?v=${photo.version}`;
}

export function uploadPhoto(file) {
  const form = new FormData();
  form.append("file", file);
  return request("photos", { method: "POST", body: form });
}

export function deletePhoto(id) {
  return request(`photos/${id}`, { method: "DELETE" });
}

export function saveSettings(changes) {
  return sendJson("PATCH", "settings", changes);
}

export async function createNewLink() {
  return (await (await sendJson("POST", "new-link")).json()).key;
}

export function controlShow(action, id) {
  return sendJson("POST", "show", { action, id });
}

export function changePhoto(id, changes) {
  return sendJson("PATCH", `photos/${id}`, changes);
}

export function tryCropUrl(photo, crop) {
  return `api/photos/${photo.id}/try-crop?${new URLSearchParams(crop)}`;
}
