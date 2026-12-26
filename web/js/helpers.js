export function describeContact(frame) {
  if (frame.online) return "Teraz";
  if (!frame.last_seen) return "Jeszcze nie było";
  const date = new Date(frame.last_seen);
  return date.toLocaleString("pl-PL", { dateStyle: "short", timeStyle: "short" });
}

export function setPressed(button, value) {
  button.setAttribute("aria-pressed", value);
}

// zmienia obraz tylko wtedy, gdy jest inny
export function setImage(image, source) {
  if (image.getAttribute("src") !== source) image.src = source;
}
