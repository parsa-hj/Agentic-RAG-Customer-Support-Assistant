const statusElement = document.getElementById("ollama-status");

function setStatusAppearance(cssClass, text, title = "") {
  if (!statusElement) return;

  statusElement.classList.remove(
    "status-checking",
    "status-online",
    "status-warning",
    "status-offline",
  );
  statusElement.classList.add(cssClass);
  statusElement.textContent = text;
  statusElement.title = title;
}

async function refreshOllamaStatus() {
  if (!statusElement) return;

  setStatusAppearance("status-checking", "Ollama: checking...");

  try {
    const response = await fetch("/api/status/ollama");
    if (!response.ok) {
      throw new Error(`Status request failed (${response.status})`);
    }

    const payload = await response.json();

    if (payload.connected && payload.model_available) {
      setStatusAppearance(
        "status-online",
        `Ollama: connected (${payload.model})`,
        payload.detail,
      );
      return;
    }

    if (payload.connected && !payload.model_available) {
      setStatusAppearance(
        "status-warning",
        `Ollama: connected, model missing (${payload.model})`,
        payload.detail,
      );
      return;
    }

    setStatusAppearance("status-offline", "Ollama: offline", payload.detail);
  } catch (error) {
    setStatusAppearance(
      "status-offline",
      "Ollama: offline",
      "Unable to read status endpoint.",
    );
  }
}

refreshOllamaStatus();
setInterval(refreshOllamaStatus, 15000);
