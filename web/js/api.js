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

export async function getPhotos() {
  const response = await request("photos");
  return (await response.json()).photos;
}

export function previewUrl(id) {
  return `api/photos/${id}/preview`;
}

export async function uploadPhoto(file) {
  const form = new FormData();
  form.append("file", file);
  await request("photos", { method: "POST", body: form });
}

export async function deletePhoto(id) {
  await request(`photos/${id}`, { method: "DELETE" });
}
