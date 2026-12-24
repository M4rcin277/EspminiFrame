const clock = document.querySelector("#clock");

export function startClock() {
  showTime();
  setInterval(showTime, 1000);
}

function showTime() {
  const now = new Date();
  clock.textContent = now.toLocaleTimeString("pl-PL", { hour: "2-digit", minute: "2-digit" });
}
