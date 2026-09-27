const form = document.querySelector("#chat-form");
const input = document.querySelector("#message-input");
const messages = document.querySelector("#messages");
const chatScroll = document.querySelector("#chat-scroll");
const sendButton = document.querySelector(".send-button");
const suggestions = document.querySelector("#suggestions");
const sourceList = document.querySelector("#source-list");
const sourceInput = document.querySelector("#source-input");
const history = [];

document.querySelector("#logout-button").addEventListener("click", async () => {
  await fetch("/api/auth/logout", { method: "POST" }).catch(() => {});
  window.location.assign("/login");
});

function scrollToLatest() {
  chatScroll.scrollTop = chatScroll.scrollHeight;
}

function addMessage(role, text, { typing = false } = {}) {
  const row = document.createElement("div");
  row.className = `message-row ${role === "user" ? "user-row" : "bot-row"}`;
  if (role !== "user") {
    const avatar = document.createElement("span");
    avatar.className = "message-avatar";
    avatar.textContent = "n.";
    row.append(avatar);
  }

  const content = document.createElement("div");
  content.className = "message-content";
  const sender = document.createElement("span");
  sender.className = "sender";
  const time = new Intl.DateTimeFormat([], { hour: "numeric", minute: "2-digit" }).format(new Date());
  sender.innerHTML = role === "user" ? `YOU <time>${time}</time>` : `ATLAS <time>${time}</time>`;
  const bubble = document.createElement("div");
  bubble.className = `bubble ${role === "user" ? "user-bubble" : "bot-bubble"}${typing ? " typing-bubble" : ""}`;
  if (typing) {
    bubble.setAttribute("aria-label", "Assistant is typing");
    for (let index = 0; index < 3; index += 1) bubble.append(document.createElement("span"));
  } else {
    bubble.textContent = text;
  }
  content.append(sender, bubble);
  row.append(content);
  messages.append(row);
  scrollToLatest();
  return bubble;
}

function addReferences(bubble, references) {
  if (!references?.length) return;
  const list = document.createElement("div");
  list.className = "source-citations";
  list.setAttribute("aria-label", "Answer sources");
  const label = document.createElement("span");
  label.className = "citation-label";
  label.textContent = "SOURCES";
  list.append(label);
  for (const reference of references) {
    const item = document.createElement("span");
    item.className = "citation-item";
    item.textContent = reference.section && reference.section !== "Overview"
      ? `${reference.name} · ${reference.section}`
      : reference.name;
    list.append(item);
  }
  bubble.after(list);
}

function addHandoffLink(bubble, email) {
  if (!email) return;
  const link = document.createElement("a");
  link.className = "handoff-link";
  link.href = `mailto:${encodeURIComponent(email)}`;
  link.textContent = `Email support: ${email}`;
  bubble.after(link);
}

async function sendMessage(value) {
  const message = value.trim();
  if (!message || sendButton.disabled) return;
  addMessage("user", message);
  history.push({ role: "user", content: message });
  input.value = "";
  input.style.height = "auto";
  suggestions.hidden = true;
  sendButton.disabled = true;
  const bubble = addMessage("assistant", "", { typing: true });

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history: history.slice(-8, -1) }),
    });
    if (!response.ok || !response.body) {
      if (response.status === 401) {
        window.location.assign("/login");
        return;
      }
      const error = await response.json().catch(() => ({}));
      throw new Error(error.error || "The assistant couldn't respond. Please try again.");
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let pending = "";
    let answer = "";
    let references = [];
    let handoffEmail = "";
    let mode = "local";
    while (true) {
      const { value: chunk, done } = await reader.read();
      if (done) break;
      pending += decoder.decode(chunk, { stream: true });
      const events = pending.split("\n\n");
      pending = events.pop() || "";
      for (const event of events) {
        const line = event.split("\n").find((part) => part.startsWith("data: "));
        if (!line) continue;
        const data = JSON.parse(line.slice(6));
        if (data.text) {
          answer += data.text;
          bubble.classList.remove("typing-bubble");
          bubble.removeAttribute("aria-label");
          bubble.replaceChildren(document.createTextNode(answer));
          scrollToLatest();
        }
        if (data.done) {
          mode = data.mode;
          references = data.sources || [];
          handoffEmail = data.handoffEmail || "";
        }
      }
    }
    if (!answer) throw new Error("The assistant returned an empty response. Please try again.");
    addReferences(bubble, references);
    addHandoffLink(bubble, handoffEmail);
    history.push({ role: "assistant", content: answer });
    document.querySelector("#mode-label").textContent = mode === "conversation"
      ? "Friendly conversation"
      : mode === "generative" ? "RAG + AI · online" : "RAG · local answers";
    document.querySelector("#detail-mode").textContent = mode === "conversation"
      ? "Chat with Atlas"
      : mode === "generative" ? "AI answers grounded in sources" : "Local retrieval ready";
  } catch (error) {
    bubble.classList.remove("typing-bubble");
    bubble.removeAttribute("aria-label");
    bubble.textContent = error.message;
    bubble.style.borderColor = "#e6a18b";
  } finally {
    sendButton.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(input.value);
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = `${Math.min(input.scrollHeight, 110)}px`;
});

document.querySelectorAll("[data-message]").forEach((button) => {
  button.addEventListener("click", () => sendMessage(button.dataset.message));
});

async function refreshSources() {
  const response = await fetch("/api/sources");
  const data = await response.json();
  sourceList.replaceChildren();
  document.querySelector("#source-count").textContent = `${data.sources.length} SOURCES`;
  if (!data.sources.length) {
    const empty = document.createElement("span");
    empty.className = "source-loading";
    empty.textContent = "No sources yet";
    sourceList.append(empty);
    return;
  }
  for (const path of data.sources) {
    const item = document.createElement("div");
    item.className = "source-entry";
    const icon = document.createElement("span");
    icon.className = "source-file-icon";
    icon.textContent = path.toLowerCase().endsWith(".md") ? "MD" : "TXT";
    const name = document.createElement("span");
    name.className = "source-name";
    name.textContent = path.split("/").at(-1);
    name.title = path;
    item.append(icon, name);
    sourceList.append(item);
  }
}

document.querySelector("#add-source").addEventListener("click", () => sourceInput.click());
sourceInput.addEventListener("change", async () => {
  const status = document.querySelector("#upload-status");
  const files = [...sourceInput.files];
  for (const file of files) {
    status.textContent = `Adding ${file.name}...`;
    try {
      const response = await fetch("/api/sources", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: file.name, content: await file.text() }),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Unable to add this source");
      status.textContent = `Added ${result.name}`;
    } catch (error) {
      status.textContent = error.message;
    }
  }
  sourceInput.value = "";
  await refreshSources();
});

fetch("/api/status")
  .then((response) => response.json())
  .then((status) => {
    const label = status.mode === "generative" ? `RAG + AI · ${status.model}` : "RAG · local answers";
    document.querySelector("#mode-label").textContent = label;
    document.querySelector("#detail-mode").textContent = status.mode === "generative" ? "AI answers grounded in sources" : "Local retrieval ready";
  })
  .catch(() => {
    document.querySelector("#mode-label").textContent = "Assistant unavailable";
  });

refreshSources().catch(() => {
  sourceList.textContent = "Unable to load sources";
});