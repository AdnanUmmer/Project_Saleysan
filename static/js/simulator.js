/* Saleysan USSD simulator
   Screens come from the "How it works" steps in the admin (json_script #sim-data).
   Flow: idle (dial the code) → step screens (press the highlighted key) → done (SMS receipt). */
(function () {
  "use strict";
  var root = document.querySelector("[data-sim]");
  var dataEl = document.getElementById("sim-data");
  if (!root || !dataEl) return;

  var data = JSON.parse(dataEl.textContent);
  var steps = data.steps || [];
  var code = (data.code || "*000#").replace(/\s/g, "");
  if (!steps.length) return;

  var lcd = root.querySelector(".lcd-body");
  var hint = root.querySelector(".sim-hint");
  var sms = root.querySelector(".sim-sms");
  var list = document.querySelectorAll("[data-sim-step]");
  var keys = root.querySelectorAll("[data-key]");

  var state = { phase: "idle", i: 0, typed: "" };
  var busy = false;

  function esc(s) { var d = document.createElement("div"); d.textContent = s; return d.innerHTML; }
  function keyHtml(k) {
    var label = { ok: "OK", call: "Call", end: "End" }[k] || k;
    return '<span class="key">' + esc(label) + "</span>";
  }

  function expected() {
    if (state.phase === "idle") return state.typed.length < code.length ? code[state.typed.length] : "call";
    if (state.phase === "done") return "end";
    var lines = steps[state.i].screen;
    for (var j = 1; j < lines.length; j++) { if (/^\s*1[.)]/.test(lines[j])) return "1"; }
    return "ok";
  }

  function render() {
    var html = "";
    if (state.phase === "idle") {
      html += '<div class="lcd-title">' + (state.typed ? "Dialing" : "Ready") + "</div>";
      html += '<div class="lcd-input">' + esc(state.typed) + '<span class="lcd-caret"></span></div>';
      html += '<div class="lcd-hint"><span>Menu</span><span>' + (state.typed ? "Clear" : "Names") + "</span></div>";
    } else {
      var lines = steps[state.i].screen;
      var exp = expected();
      html += '<div class="lcd-title">' + esc(lines[0] || "") + "</div>";
      for (var j = 1; j < lines.length; j++) {
        var sel = exp === "1" && /^\s*1[.)]/.test(lines[j]);
        html += '<div class="lcd-line' + (sel ? " sel" : "") + '">' + esc(lines[j]) + "</div>";
      }
      html += '<div class="lcd-hint"><span>' + (state.phase === "done" ? "Exit" : "Send") + "</span><span>Back</span></div>";
    }
    lcd.innerHTML = html;

    var exp2 = expected();
    keys.forEach(function (b) { b.classList.toggle("expect", b.getAttribute("data-key") === exp2); });

    if (state.phase === "idle") {
      hint.innerHTML = state.typed.length < code.length
        ? "Type " + code.split("").map(keyHtml).join("") + " or just press " + keyHtml("call")
        : "Now press " + keyHtml("call");
    } else if (state.phase === "done") {
      hint.innerHTML = "Done. Press " + keyHtml("end") + " to start again";
    } else {
      hint.innerHTML = "Press " + keyHtml(exp2) + " to continue";
    }

    var active = state.phase === "idle" ? 0 : state.i;
    list.forEach(function (li, idx) {
      li.classList.toggle("active", idx === active);
      var btn = li.querySelector("button"); if (btn) btn.setAttribute("aria-current", idx === active ? "step" : "false");
    });
    if (sms) sms.classList.toggle("show", state.phase === "done");
  }

  function connecting(next) {
    busy = true;
    lcd.innerHTML = '<div class="lcd-title">' + esc(code) + '</div><div class="lcd-line">USSD code running…</div>';
    setTimeout(function () { busy = false; next(); render(); }, 750);
  }

  function press(k) {
    if (busy) return;
    if (k === "end") { state = { phase: "idle", i: 0, typed: "" }; render(); return; }
    var exp = expected();
    if (state.phase === "idle") {
      if (k === "call") { state.typed = code; connecting(function () { state.phase = "step"; state.i = 0; }); return; }
      if (k === exp) { state.typed += k; render(); return; }
      if (/^[0-9*#]$/.test(k)) { flash(); }
      return;
    }
    if (state.phase === "done") { flash(); return; }
    if (k === exp || (exp === "ok" && k === "call")) {
      if (state.i === steps.length - 1) { state.phase = "done"; } else { state.i++; }
      render();
      return;
    }
    flash();
  }

  function flash() {
    hint.animate && hint.animate([{ transform: "translateX(0)" }, { transform: "translateX(-5px)" }, { transform: "translateX(5px)" }, { transform: "translateX(0)" }], { duration: 260 });
  }

  keys.forEach(function (b) {
    b.addEventListener("click", function () { press(b.getAttribute("data-key")); });
  });
  list.forEach(function (li, idx) {
    var btn = li.querySelector("button");
    if (btn) btn.addEventListener("click", function () {
      if (idx === 0) { state = { phase: "idle", i: 0, typed: "" }; }
      else { state = { phase: "step", i: idx, typed: code }; }
      render();
    });
  });

  // Physical keyboard while the simulator is on screen
  var visible = false;
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (e) { visible = e[0].isIntersecting; }, { threshold: 0.4 }).observe(root);
  }
  document.addEventListener("keydown", function (e) {
    if (!visible || e.target.closest("input, textarea, select")) return;
    var map = { Enter: state.phase === "idle" ? "call" : "ok", Escape: "end" };
    var k = map[e.key] || (/^[0-9*#]$/.test(e.key) ? e.key : null);
    if (k) { e.preventDefault(); press(k); }
  });

  render();
})();
