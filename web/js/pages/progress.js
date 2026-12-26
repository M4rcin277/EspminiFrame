const box = document.querySelector("#progress");
const bar = document.querySelector("#progress-bar");
const text = document.querySelector("#progress-text");
let seconds = 0;
let interval = 30;

export function renderProgress(frame) {
  const visible = frame.online && frame.playing && frame.current_photo_id !== null;
  box.hidden = !visible;
  seconds = frame.shown_for_s;
  interval = frame.interval_s;
  draw();
}

function draw() {
  if (seconds > interval) seconds = interval;
  bar.style.width = (seconds / interval) * 100 + "%";
  text.textContent = `${seconds} s / ${interval} s`;
}

// między odpowiedziami serwera strona liczy sekundy sama
function addSecond() {
  seconds += 1;
  draw();
}

setInterval(addSecond, 1000);
