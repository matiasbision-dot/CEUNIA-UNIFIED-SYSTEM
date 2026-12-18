(() => {
  "use strict";
  const $ = (selector) => document.querySelector(selector);
  const mic = $("#voiceButton");
  const status = $("#status");
  const result = $("#result");
  const resultTitle = $("#resultTitle");
  const resultBody = $("#resultBody");
  const manualToggle = $("#manualToggle");
  const manualForm = $("#manualForm");
  const manualInput = $("#manualInput");
  const standardsNote = $("#standardsNote");
  let recognition = null;
  let busy = false;

  const normalize = (value) => value
    .toLocaleLowerCase("es-AR")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[’']/g, "")
    .replace(/[^a-z0-9\s]/g, " ")
    .replace(/\s+/g, " ")
    .trim();

  const standards = [
    {
      id: "food.pizza.standard",
      aliases: ["pizza", "una pizza", "pizza comun", "muzarella", "muzzarella"],
      title: "Pizza estándar",
      summary: "1 pizza mozzarella estándar",
      details: ["Cantidad: 1", "Variedad: mozzarella", "Entrega: ubicación actual, si autorizás el acceso"],
      note: "Estándar inicial del piloto CEUNIA. El proveedor debe confirmar precio, tamaño y disponibilidad."
    },
    {
      id: "mcdonalds.combo.4.ar",
      aliases: ["combo cuatro", "combo 4", "el cuatro", "mcdonalds combo cuatro", "combo cuatro mcdonalds", "combo 4 mcdonalds", "combo 4 mc donalds"],
      title: "McDonald's · Combo 4",
      summary: "1 Big Mac + 1 Coca-Cola grande + 1 papas medianas",
      details: ["Big Mac: 1", "Coca-Cola: grande, 1", "Papas fritas: medianas, 1", "Entrega: ubicación actual, si autorizás el acceso"],
      note: "Estándar definido para el piloto por el fundador. La sucursal debe confirmar menú, precio y disponibilidad."
    }
  ];

  function resolve(text) {
    const normalized = normalize(text);
    for (const standard of standards) {
      if (standard.aliases.some(alias => normalized === normalize(alias))) {
        return { kind: "standard", standard, normalized };
      }
    }
    if (/\b(combo|big mac|mcdonalds|mc donalds)\b/.test(normalized)) {
      return { kind: "needs_one_detail", question: "¿Qué combo o producto de McDonald's querés?", normalized };
    }
    if (/\b(pizza|muzarella|muzzarella)\b/.test(normalized)) {
      return { kind: "standard", standard: standards[0], normalized };
    }
    return { kind: "unmapped", normalized };
  }

  function showResult(title, summary, details, note, statusText) {
    resultTitle.textContent = title;
    resultBody.replaceChildren();
    const summaryNode = document.createElement("p");
    summaryNode.className = "summary";
    summaryNode.textContent = summary;
    resultBody.append(summaryNode);
    const list = document.createElement("ul");
    for (const item of details) {
      const li = document.createElement("li");
      li.textContent = item;
      list.append(li);
    }
    resultBody.append(list);
    const noteNode = document.createElement("p");
    noteNode.className = "note";
    noteNode.textContent = note;
    resultBody.append(noteNode);
    result.hidden = false;
    status.textContent = statusText;
  }

  function locateAndResolve(text) {
    const resolution = resolve(text);
    if (resolution.kind === "needs_one_detail") {
      showResult("Falta un dato esencial", resolution.question, [], "ONECLICK pregunta solo cuando no existe un estándar definido para esa expresión.", "Necesitamos una precisión para continuar.");
      return;
    }
    if (resolution.kind === "unmapped") {
      showResult("Intención recibida", "Todavía no hay un estándar configurado para: " + text, [], "Podés escribirlo con otras palabras. El catálogo de estándares se amplía con evidencia y preferencias confirmadas.", "Intención reconocida; resolución pendiente de configuración.");
      return;
    }

    const standard = resolution.standard;
    showResult(standard.title, standard.summary, standard.details, standard.note, "Estándar interpretado. Verificando ubicación…");

    if (!standard.location_required) return;
    if (!("geolocation" in navigator)) {
      status.textContent = "Estándar interpretado. Este dispositivo no ofrece geolocalización; habilitá una ubicación o elegí una dirección.";
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const lat = position.coords.latitude;
        const lon = position.coords.longitude;
        // Keep coordinates in memory only. Do not send them to a server in this prototype.
        status.textContent = "Ubicación autorizada y obtenida. Solicitud preparada en modo demostración; todavía no se envió a ningún proveedor.";
        const location = document.createElement("p");
        location.className = "location";
        location.textContent = "Ubicación del dispositivo: disponible (coordenadas protegidas en esta demo).";
        resultBody.append(location);
        result.dataset.locationAvailable = "true";
        result.dataset.locationLat = String(lat);
        result.dataset.locationLon = String(lon);
      },
      (error) => {
        const messages = {
          1: "Permiso de ubicación no concedido.",
          2: "La ubicación no está disponible en este momento.",
          3: "La consulta de ubicación tardó demasiado."
        };
        status.textContent = "Estándar interpretado. " + (messages[error.code] || "No se pudo obtener la ubicación.") + " Podés habilitarla para continuar.";
        result.dataset.locationAvailable = "false";
      },
      { enableHighAccuracy: false, timeout: 8000, maximumAge: 60000 }
    );
  }

  function listen() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      status.textContent = "Este navegador no ofrece dictado integrado. Usá «Escribir» como alternativa.";
      manualForm.hidden = false;
      manualInput.focus();
      return;
    }
    if (busy) return;
    busy = true;
    mic.classList.add("listening");
    mic.setAttribute("aria-label", "Escuchando. Tocar para cancelar");
    status.textContent = "Te escucho. Decí una sola cosa.";
    recognition = new SpeechRecognition();
    recognition.lang = "es-AR";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript?.trim();
      if (transcript) {
        $("#heard").textContent = "Escuché: " + transcript;
        locateAndResolve(transcript);
      } else {
        status.textContent = "No llegó una frase reconocible. Probá otra vez.";
      }
    };
    recognition.onerror = (event) => {
      status.textContent = event.error === "not-allowed"
        ? "Falta permiso de micrófono. Podés habilitarlo o escribir."
        : "No se pudo completar la captura de voz. Probá otra vez o escribí.";
    };
    recognition.onend = () => {
      busy = false;
      mic.classList.remove("listening");
      mic.setAttribute("aria-label", "Pulsar para hablar");
      recognition = null;
    };
    try { recognition.start(); }
    catch (_) {
      busy = false;
      mic.classList.remove("listening");
      status.textContent = "El micrófono está ocupado. Probá otra vez.";
    }
  }

  mic.addEventListener("click", () => {
    if (busy && recognition) {
      recognition.stop();
      status.textContent = "Captura cancelada.";
      return;
    }
    listen();
  });

  manualToggle.addEventListener("click", () => {
    manualForm.hidden = !manualForm.hidden;
    if (!manualForm.hidden) manualInput.focus();
  });

  manualForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = manualInput.value.trim();
    if (!text) return;
    $("#heard").textContent = "Escribiste: " + text;
    locateAndResolve(text);
  });

  if ("serviceWorker" in navigator && location.protocol.startsWith("http")) {
    window.addEventListener("load", () => navigator.serviceWorker.register("./sw.js").catch(() => {}));
  }

  standardsNote.textContent = "Estándares de demostración: pizza → mozzarella · combo cuatro → Big Mac + Coca-Cola grande + papas medianas.";
})();