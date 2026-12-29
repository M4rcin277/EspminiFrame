export function setPressed(button, value) {
  button.setAttribute("aria-pressed", value);
}

// zmienia obraz tylko wtedy, gdy jest inny
export function setImage(image, source) {
  if (image.getAttribute("src") !== source) image.src = source;
}
