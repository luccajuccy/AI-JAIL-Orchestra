async function refreshState() {
  const log = document.querySelector("[data-live-log]");
  const sandboxes = document.querySelector("[data-bind='active_sandboxes']");
  if (!log && !sandboxes) return;
  const response = await fetch("/api/state", { headers: { Accept: "application/json" } });
  const state = await response.json();
  if (sandboxes) sandboxes.textContent = state.metrics.active_sandboxes;
  if (log) {
    log.innerHTML = state.events.slice(0, 12).map((event) => (
      `<p><time>${event.time}</time><span>[${event.channel}]</span> ${event.message}</p>`
    )).join("");
  }
}

setInterval(refreshState, 1800);

