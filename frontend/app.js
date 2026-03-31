function prettyJson(value) {
  try {
    return JSON.stringify(value, null, 2);
  } catch (_) {
    return String(value);
  }
}

function formatDate(dateString) {
  const date = new Date(dateString);
  if (Number.isNaN(date.getTime())) {
    return dateString;
  }
  return date.toLocaleString();
}

function getEndpointIdFromUrl() {
  const params = new URLSearchParams(window.location.search);
  return params.get("endpoint");
}

async function copyText(text) {
  await navigator.clipboard.writeText(text);
}

async function createEndpoint() {
  const button = document.getElementById("create-endpoint");
  const output = document.getElementById("endpoint-output");
  const inspectLink = document.getElementById("inspect-link");

  button.disabled = true;
  output.textContent = "Creating endpoint...";

  try {
    const response = await fetch("/api/create", { method: "POST" });
    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }

    const data = await response.json();
    output.textContent = data.url;
    inspectLink.href = `/inspect?endpoint=${encodeURIComponent(data.endpoint_id)}`;
    inspectLink.textContent = "Open inspector";
    inspectLink.style.display = "inline-block";
  } catch (error) {
    output.textContent = `Error: ${error.message}`;
  } finally {
    button.disabled = false;
  }
}

function requestCard(record) {
  const card = document.createElement("article");
  card.className = "request-card";

  const methodClass = `method-${record.method.toLowerCase()}`;
  const payload = prettyJson(record);

  card.innerHTML = `
    <header class="request-header">
      <strong class="method-pill ${methodClass}">${record.method}</strong>
      <span>${formatDate(record.created_at)}</span>
      <span class="ip">${record.client_ip || "unknown ip"}</span>
      <button class="copy-btn" type="button">Copy</button>
    </header>
    <section>
      <h4>Headers</h4>
      <pre>${prettyJson(record.headers)}</pre>
    </section>
    <section>
      <h4>Query</h4>
      <pre>${prettyJson(record.query)}</pre>
    </section>
    <section>
      <h4>Body</h4>
      <pre>${record.body || "<empty>"}</pre>
    </section>
  `;

  const button = card.querySelector(".copy-btn");
  button.addEventListener("click", async () => {
    try {
      await copyText(payload);
      button.textContent = "Copied";
      setTimeout(() => {
        button.textContent = "Copy";
      }, 1200);
    } catch (_) {
      button.textContent = "Copy failed";
      setTimeout(() => {
        button.textContent = "Copy";
      }, 1200);
    }
  });

  return card;
}

function appendRecord(record) {
  const container = document.getElementById("requests");
  container.prepend(requestCard(record));
}

async function loadRecords(endpointId) {
  const container = document.getElementById("requests");
  container.innerHTML = "<p>Loading requests...</p>";

  try {
    const response = await fetch(`/api/inspect/${encodeURIComponent(endpointId)}`);
    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }
    const records = await response.json();
    container.innerHTML = "";

    if (!records.length) {
      container.innerHTML = "<p>No requests captured yet.</p>";
      return;
    }

    records.forEach((record) => container.append(requestCard(record)));
  } catch (error) {
    container.innerHTML = `<p>Error: ${error.message}</p>`;
  }
}

function connectSocket(endpointId) {
  const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
  const socket = new WebSocket(
    `${protocol}//${window.location.host}/ws/${encodeURIComponent(endpointId)}`,
  );
  const status = document.getElementById("socket-status");

  socket.onopen = () => {
    status.textContent = "Live updates connected";
    setInterval(() => {
      if (socket.readyState === WebSocket.OPEN) {
        socket.send("ping");
      }
    }, 25000);
  };

  socket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    const container = document.getElementById("requests");
    if (container.textContent.includes("No requests captured yet.")) {
      container.innerHTML = "";
    }
    appendRecord(data);
  };

  socket.onclose = () => {
    status.textContent = "Live updates disconnected";
  };
}

async function deleteEndpoint(endpointId) {
  const confirmed = window.confirm("Delete all captured requests for this endpoint?");
  if (!confirmed) {
    return;
  }

  const response = await fetch(`/api/endpoint/${encodeURIComponent(endpointId)}`, {
    method: "DELETE",
  });
  if (response.ok) {
    await loadRecords(endpointId);
  }
}

function init() {
  const isIndex = Boolean(document.getElementById("create-endpoint"));
  if (isIndex) {
    document.getElementById("create-endpoint").addEventListener("click", createEndpoint);
    return;
  }

  const endpointId = getEndpointIdFromUrl();
  const endpointDisplay = document.getElementById("endpoint-id");
  const webhookDisplay = document.getElementById("webhook-url");
  const deleteButton = document.getElementById("delete-endpoint");

  if (!endpointId) {
    endpointDisplay.textContent = "Missing endpoint query param.";
    return;
  }

  endpointDisplay.textContent = endpointId;
  webhookDisplay.textContent = `${window.location.origin}/webhook/${endpointId}`;
  loadRecords(endpointId);
  connectSocket(endpointId);
  deleteButton.addEventListener("click", () => deleteEndpoint(endpointId));
}

window.addEventListener("DOMContentLoaded", init);
