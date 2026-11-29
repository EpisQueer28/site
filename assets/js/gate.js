(function () {
  var HASH = "da6d18dca256de7f64f3aa1d6dc206f5614ca911b7eb012d539b88f31842b666";
  var KEY = "eq28-access";

  try {
    if (localStorage.getItem(KEY) === HASH) return;
  } catch (e) {}

  var root = document.documentElement;
  var style = document.createElement("style");
  style.textContent = "html.gated, html.gated body { background: #fff; } html.gated body { visibility: hidden; }";
  document.head.appendChild(style);
  root.classList.add("gated");

  function sha256(text) {
    return crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)).then(function (buffer) {
      return Array.from(new Uint8Array(buffer), function (b) {
        return b.toString(16).padStart(2, "0");
      }).join("");
    });
  }

  addEventListener("DOMContentLoaded", function () {
    var answer = prompt("Site en construction.\nMot de passe :");
    if (answer === null || !window.crypto || !crypto.subtle) return;
    sha256(answer).then(function (hash) {
      if (hash !== HASH) return;
      try { localStorage.setItem(KEY, HASH); } catch (e) {}
      root.classList.remove("gated");
    });
  });
})();
