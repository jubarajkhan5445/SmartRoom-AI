const $ = id => document.getElementById(id);
let cameraWasOn = false;
const reloadVideo = () => $("video").src = "/video?t=" + Date.now();

async function update() {
  try {
    const res = await fetch("/api/status");
    if (res.status === 401) return location.assign("/login");
    if (!res.ok) throw new Error();
    const s = await res.json();
    $("persons").textContent = s.persons ?? "UNKNOWN";
    $("confidence").textContent = s.confidence ? `Confidence ${s.confidence}%` : "";
    $("room").textContent = s.room;
    $("motion").textContent = s.motion === null ? "UNKNOWN" : s.motion ? "DETECTED" : "NONE";
    $("brightness").textContent = s.brightness === null ? "UNKNOWN" : s.brightness + "%";
    $("level").textContent = s.level;
    $("meter").value = s.brightness ?? 0;
    $("fan").textContent = s.fan;
    $("light").textContent = s.light;
    $("updated").textContent = s.updated;
    $("error").textContent = s.error;
    $("system").textContent = !s.camera ? "Camera offline" : s.error ? "Limited" : "Online";
    $("system").className = "pill" + (s.camera && !s.error ? " ok" : "");
    if (s.camera && !cameraWasOn) reloadVideo();
    cameraWasOn = s.camera;
  } catch {
    $("system").textContent = "Server offline";
    $("system").className = "pill";
    for (const id of ["persons", "room", "motion", "brightness", "fan", "light"]) $(id).textContent = "UNKNOWN";
    cameraWasOn = false;
  }
  setTimeout(update, 1000);
}
update();
