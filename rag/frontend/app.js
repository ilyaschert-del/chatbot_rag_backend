// frontend/app.js

const API_URL = "http://127.0.0.1:8000/ask";

const chatToggle = document.getElementById("chat-toggle");
const chatWidget = document.getElementById("chat-widget");
const chatClose = document.getElementById("chat-close");
const chatMessages = document.getElementById("chat-messages");
const chatInput = document.getElementById("chat-input");
const chatSend = document.getElementById("chat-send");

// Open / close widget
chatToggle.addEventListener("click", () => {
  chatWidget.classList.toggle("hidden");
});

chatClose.addEventListener("click", () => {
  chatWidget.classList.add("hidden");
});

// Send on button click or Enter
chatSend.addEventListener("click", sendMessage);
chatInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

async function sendMessage() {
  const question = chatInput.value.trim();
  if (!question) return;

  appendMessage("user", question);
  chatInput.value = "";
  chatInput.disabled = true;
  chatSend.disabled = true;

  const loadingId = appendMessage("bot", "Assistant is thinking...");

  try {
    const url = `${API_URL}?question=${encodeURIComponent(question)}`;
    const res = await fetch(url, {
      method: "POST",
      headers: {
        "Accept": "application/json"
      }
    });

    const data = await res.json();

    // Remove loading message
    removeMessage(loadingId);

    if (data.error && !data.answer) {
      appendMessage("bot", "Une erreur est survenue : " + data.error);
    } else {
      appendMessage("bot", data.answer || JSON.stringify(data));
    }
  } catch (err) {
    removeMessage(loadingId);
    appendMessage("bot", "Erreur réseau : " + err.message);
  } finally {
    chatInput.disabled = false;
    chatSend.disabled = false;
    chatInput.focus();
  }
}

// Helpers to manage DOM messages
let messageCounter = 0;

function appendMessage(role, text) {
  const id = `msg-${messageCounter++}`;

  const div = document.createElement("div");
  div.className = `message ${role}`;
  div.id = id;
  div.textContent = text;

  chatMessages.appendChild(div);
  chatMessages.scrollTop = chatMessages.scrollHeight;
  return id;
}

function removeMessage(id) {
  const el = document.getElementById(id);
  if (el && el.parentNode) {
    el.parentNode.removeChild(el);
  }
}
