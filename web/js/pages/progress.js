const box = document.querySelector("#progress");
const bar = document.querySelector("#progress-bar");
const text = document.querySelector("#progress-text");
let shownSince = 0;
let interval = 30;

export function renderProgress(frame, hasCurrent) {
  box.hidden = !(hasCurrent && frame.online && frame.playing);
  interval = frame.interval_s;
  shownSince = Date.now() - frame.shown_for_s * 1000;
  tick();
}

function tick() {
  if (box.hidden) return;
  const elapsed = Math.min(Math.floor((Date.now() - shownSince) / 1000), interval);
  bar.style.width = `${(elapsed / interval) * 100}%`;
  text.textContent = `${elapsed} s / ${interval} s`;
}

setInterval(tick, 1000);
