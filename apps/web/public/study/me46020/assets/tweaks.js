(function () {
  var KEY = (window.ME_PFX || "app:") + "side2";
  var btn = document.createElement("button");
  btn.id = "side-toggle";
  btn.type = "button";
  function set(collapsed) {
    document.body.classList.toggle("side-collapsed", collapsed);
    btn.textContent = collapsed ? "☰" : "«";
    btn.setAttribute("aria-expanded", String(!collapsed));
    btn.setAttribute("aria-label", collapsed ? "Show course menu" : "Hide course menu");
    btn.title = collapsed ? "Show menu ([)" : "Hide menu ([)";
    try { localStorage.setItem(KEY, collapsed ? "1" : "0"); } catch (e) { }
  }
  btn.addEventListener("click", function () { set(!document.body.classList.contains("side-collapsed")); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "[" && !e.ctrlKey && !e.metaKey && !e.altKey && !/^(INPUT|TEXTAREA|SELECT)$/.test((e.target || {}).tagName || "")) set(!document.body.classList.contains("side-collapsed"));
  });
  function init() {
    document.body.appendChild(btn);
    var v = null;
    try { v = localStorage.getItem(KEY); } catch (e) { }
    set(v === null ? true : v === "1");
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
(function () {
  var KEY = (window.ME_PFX || "app:") + "hideAns";
  var lab = document.createElement("label");
  lab.id = "ans-toggle";
  lab.innerHTML = '<input type="checkbox"> Hide answers';
  var cb = lab.firstChild;
  function apply(hide) {
    document.querySelectorAll("details.solve").forEach(function (d) { d.open = !hide; });
  }
  cb.addEventListener("change", function () {
    try { localStorage.setItem(KEY, cb.checked ? "1" : "0"); } catch (e) { }
    apply(cb.checked);
  });
  function init() {
    try { cb.checked = localStorage.getItem(KEY) === "1"; } catch (e) { }
    document.body.appendChild(lab);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
document.addEventListener("load", function (e) { var t = e.target; if (t && t.tagName === "IMG") t.classList.add("ld"); }, true);
