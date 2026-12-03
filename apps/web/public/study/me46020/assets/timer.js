(function () {
  var K = "pomo-v1", WORK = 25 * 60, BREAK = 5 * 60, LONG = 15 * 60;
  function load() { try { return JSON.parse(localStorage.getItem(K)) || {}; } catch (e) { return {}; } }
  function save(s) { localStorage.setItem(K, JSON.stringify(s)); }
  var s = load();
  if (!s.mode) s = { mode: "work", left: WORK, end: 0, done: 0 };
  var el = document.createElement("div");
  el.id = "pomo";
  el.innerHTML = '<button type="button" class="pm-main" aria-label="Start or pause the study timer"></button><button type="button" class="pm-x" aria-label="Reset timer">&#8635;</button>';
  var css = document.createElement("style");
  css.textContent = "#pomo{position:fixed;left:10px;bottom:calc(70px + env(safe-area-inset-bottom,0px));z-index:60;display:flex;gap:4px;font:600 14px/1 system-ui,sans-serif}" +
    "#pomo button{border:0;border-radius:999px;padding:.5rem .75rem;cursor:pointer;box-shadow:0 2px 8px rgba(0,0,0,.18)}" +
    "#pomo .pm-main{background:#1f3a5f;color:#fff;min-width:7.5rem}#pomo.brk .pm-main{background:#1d7a46}#pomo.idle .pm-main{background:#555}" +
    "#pomo .pm-x{background:#fff;color:#333}@media(min-width:900px){#pomo{bottom:16px}}";
  document.head.appendChild(css);
  function left() { return s.end ? Math.max(0, Math.round((s.end - Date.now()) / 1000)) : s.left; }
  function beep() {
    try { var a = new (window.AudioContext || window.webkitAudioContext)(), o = a.createOscillator(), g = a.createGain(); o.connect(g); g.connect(a.destination); o.frequency.value = 880; g.gain.value = .15; o.start(); setTimeout(function () { o.stop(); a.close(); }, 600); } catch (e) { }
    try { navigator.vibrate && navigator.vibrate([200, 100, 200]); } catch (e) { }
  }
  function next() {
    if (s.mode === "work") { s.done += 1; s.mode = "break"; s.left = s.done % 4 === 0 ? LONG : BREAK; }
    else { s.mode = "work"; s.left = WORK; }
    s.end = Date.now() + s.left * 1000; save(s); beep();
  }
  function draw() {
    var l = left();
    if (s.end && l <= 0) next(), l = left();
    var m = Math.floor(l / 60), sec = l % 60;
    el.className = !s.end ? "idle" : (s.mode === "break" ? "brk" : "");
    el.firstChild.textContent = (s.mode === "work" ? "Focus " : "Break ") + m + ":" + (sec < 10 ? "0" : "") + sec + (s.end ? "" : " ▶") + "  · " + s.done;
    el.firstChild.title = s.done + " pomodoros done today. Tap to " + (s.end ? "pause" : "start") + ".";
  }
  el.firstChild.onclick = function () {
    if (s.end) { s.left = left(); s.end = 0; } else { s.end = Date.now() + left() * 1000; }
    save(s); draw();
  };
  el.lastChild.onclick = function () { s = { mode: "work", left: WORK, end: 0, done: s.done }; save(s); draw(); };
  var day = new Date().toDateString();
  if (s.day !== day) { s.done = 0; s.day = day; save(s); }
  function mount() { document.body.appendChild(el); draw(); setInterval(draw, 1000); }
  if (document.body) mount(); else document.addEventListener("DOMContentLoaded", mount);
})();
