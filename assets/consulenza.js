/* Modulo /consulenza/ — nessuna dipendenza. Invio: data-endpoint (POST FormData) oppure mailto. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");
  var form = document.getElementById("richiesta-form");
  if (!form) return;
  var bisogno = form.elements["bisogno"];
  var exitBox = document.getElementById("uscita-wyscout");
  var submitBtn = document.getElementById("invia");
  var esito = document.getElementById("esito");
  var LABELS = { nome: "Nome e cognome", club_ruolo: "Club o ruolo", bisogno: "Bisogno", video_alto: "Video dall'alto", contatto: "Contatto", urgenza: "Urgenza e budget" };

  function radio(name) {
    var r = form.querySelector('input[name="' + name + '"]:checked');
    return r ? r.value : "";
  }
  function radioLabel(name) {
    var r = form.querySelector('input[name="' + name + '"]:checked');
    return r ? r.parentNode.textContent.replace(/\s+/g, " ").trim() : "";
  }
  function isExit() {
    return bisogno.value === "archivio" && radio("video_alto") === "no";
  }
  function refreshExit() {
    var out = isExit();
    exitBox.hidden = !out;
    submitBtn.disabled = out;
    if (out) { submitBtn.setAttribute("aria-disabled", "true"); } else { submitBtn.removeAttribute("aria-disabled"); }
  }
  form.addEventListener("change", refreshExit);
  refreshExit();

  function say(text, link) {
    esito.hidden = false;
    esito.textContent = text;
    if (link) {
      var a = document.createElement("a");
      a.href = link.href;
      a.textContent = link.label;
      esito.appendChild(document.createTextNode(" "));
      esito.appendChild(a);
    }
  }
  function mailtoHref() {
    var lines = [];
    ["nome", "club_ruolo", "bisogno", "video_alto", "contatto", "urgenza"].forEach(function (n) {
      var v = n === "video_alto" || n === "urgenza" ? radioLabel(n) : form.elements[n].value;
      if (n === "bisogno") { v = bisogno.options[bisogno.selectedIndex].text; }
      lines.push(LABELS[n] + ": " + v);
    });
    lines.push("Consenso al trattamento dei dati: sì");
    var to = form.getAttribute("data-mailto");
    return "mailto:" + to + "?subject=" + encodeURIComponent("Richiesta consulenza - matchanalysispro.online") + "&body=" + encodeURIComponent(lines.join("\n"));
  }
  function check() {
    var ok = true;
    Array.prototype.forEach.call(form.querySelectorAll("[required]"), function (el) {
      var bad = !el.checkValidity();
      var host = el.closest(".f") || el.closest(".privacy");
      if (host) host.classList.toggle("bad", bad);
      if (bad) ok = false;
    });
    if (!ok) { form.reportValidity(); }
    return ok;
  }

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (isExit()) { refreshExit(); exitBox.scrollIntoView({ block: "center" }); return; }
    if (form.elements["_gotcha"].value) { return; }
    if (!check()) return;
    var endpoint = (form.getAttribute("data-endpoint") || "").trim();
    var fallback = { href: mailtoHref(), label: "Apri l'email con la richiesta già scritta" };
    if (!endpoint) {
      say("Si apre la tua email con la richiesta già scritta: premi Invia lì. Se non si apre:", fallback);
      window.location.href = fallback.href;
      return;
    }
    submitBtn.disabled = true;
    say("Invio in corso…");
    fetch(endpoint, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } })
      .then(function (res) {
        if (!res.ok) throw new Error("http " + res.status);
        form.reset();
        refreshExit();
        say("Richiesta ricevuta. Ti rispondo per iscritto al contatto che hai indicato.");
      })
      .catch(function () {
        submitBtn.disabled = false;
        say("L'invio non è andato a buon fine. Puoi mandarla dalla tua email:", fallback);
      });
  });
})();
