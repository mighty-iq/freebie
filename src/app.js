// Tot ce face pagina în plus față de HTML: copiat, trimis mai departe, progresul de citire.
// Fără el, pagina rămâne întreagă: se citește, se descarcă, formularul se trimite.
(function () {
  "use strict";

  function schimbaTextul(buton, text) {
    var vechi = buton.textContent;
    buton.textContent = text;
    setTimeout(function () { buton.textContent = vechi; }, 2200);
  }

  function copiaza(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    // Browserul din Instagram nu dă mereu acces la clipboard; varianta veche merge și acolo.
    return new Promise(function (ok, esec) {
      var zona = document.createElement("textarea");
      zona.value = text;
      zona.setAttribute("readonly", "");
      zona.style.cssText = "position:fixed;top:0;left:0;opacity:0";
      document.body.appendChild(zona);
      zona.select();
      zona.setSelectionRange(0, text.length);
      var reusit = false;
      try { reusit = document.execCommand("copy"); } catch (err) { reusit = false; }
      document.body.removeChild(zona);
      if (reusit) { ok(); } else { esec(); }
    });
  }

  document.querySelectorAll("[data-copiaza]").forEach(function (buton) {
    buton.addEventListener("click", function () {
      var sursa = buton.parentElement.querySelector("[data-text-copiat]");
      copiaza(sursa.textContent).then(
        function () { schimbaTextul(buton, "Copiat ✓"); },
        function () { schimbaTextul(buton, "Ține apăsat pe text ca să-l copiezi"); }
      );
    });
  });

  document.querySelectorAll("[data-trimite]").forEach(function (buton) {
    buton.addEventListener("click", function () {
      var adresa = location.href.split("#")[0];
      if (navigator.share) {
        navigator.share({ title: buton.dataset.titlu, url: adresa }).catch(function () {});
      } else {
        copiaza(adresa).then(
          function () { schimbaTextul(buton, "Link copiat ✓"); },
          function () { schimbaTextul(buton, adresa); }
        );
      }
    });
  });

  // Formularul de newsletter fără serviciu conectat nu trimite nimic; o spune pe loc.
  document.querySelectorAll("[data-newsletter]").forEach(function (formular) {
    if (formular.getAttribute("action")) { return; }
    formular.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var mesaj = formular.parentElement.querySelector("[data-mesaj-formular]");
      mesaj.textContent = "Formularul nu e conectat încă la un serviciu de email. Adresa ta nu a fost trimisă nicăieri.";
    });
  });

  // Linia subțire din bara de sus: cât din ghid a fost citit.
  var ghid = document.querySelector("[data-ghid]");
  var linie = document.querySelector(".progres span");
  if (ghid && linie) {
    var programat = false;
    var actualizeaza = function () {
      programat = false;
      var r = ghid.getBoundingClientRect();
      var total = r.height - window.innerHeight * 0.6;
      var parcurs = Math.min(Math.max(-r.top + window.innerHeight * 0.4, 0), total);
      linie.style.width = (total > 0 ? (parcurs / total) * 100 : 0) + "%";
    };
    window.addEventListener("scroll", function () {
      if (!programat) { programat = true; requestAnimationFrame(actualizeaza); }
    }, { passive: true });
    actualizeaza();
  }
})();
