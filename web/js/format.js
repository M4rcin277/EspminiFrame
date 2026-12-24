export function describeContact(frame) {
  if (frame.online) return "Teraz";
  if (!frame.last_seen) return "Jeszcze nie było";
  return new Date(frame.last_seen).toLocaleString("pl-PL", { dateStyle: "short", timeStyle: "short" });
}
